import json
import os
import random
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import requests

from config import ENRICHED_DIR, LLM_BASE_URL, LLM_MODEL, LLM_PARALLEL, LLM_PROMPT_VERSION, LLM_TRIES, RESULTS_DIR

DATA = ENRICHED_DIR
VERSION = LLM_PROMPT_VERSION
ANSWERS = os.path.join(DATA, f"llm_answers_{VERSION}.jsonl")
ACCURACY = os.path.join(RESULTS_DIR, "enriched", f"llm_accuracy_{VERSION}.json")


def settings():
    key = os.environ.get("LLM_API_KEY") or os.environ.get("OPENAI_API_KEY", "")
    if not key:
        sys.exit("No LLM_API_KEY: put it in .env (see README)")
    return {"LLM_API_KEY": key, "LLM_BASE_URL": LLM_BASE_URL, "LLM_MODEL": LLM_MODEL}


SYSTEM = """You are an expert e-commerce taxonomist for REES46, a large Russian online multi-category retailer, October 2019. The store sells mostly electronics and home appliances, with many Russian and Chinese brands.

The store sorts products into fine-grained categories. One category has lost its name; you get a description of its products and the list of EXISTING category names, and you name it.

### STEP 1 - closest existing name (always)
Pick the ONE existing name whose products are most like this category. It must be copied exactly from the list.
- The list is fine-grained: several names under the same first part can look alike. Read all names under the matching first part and pick the most specific one that fits, not a broader or neighbouring one.
- Clues, strongest first: brands (what do these brands make, in this price range?), then price, then purchase rate. "Also viewed" is only the shopping context of the same session; it is never the answer by itself.

### STEP 2 - new name (rarely)
Only if the closest existing name is a DIFFERENT KIND of product (not just a narrower or wider version of the same kind), also give a new name:
- lowercase, levels joined by dots from general to specific, underscores inside a level
- start with an existing first part when one fits (the first parts in the list), otherwise a new short first part
- it must not repeat or rephrase an existing name
Otherwise set "new_name" to null. When in doubt, use null.

### OUTPUT
JSON only:
{"closest_existing": "<exact name from the list>", "new_name": null or "<new name>", "confidence": <0.0-1.0, the probability that closest_existing is exactly right>, "reason": "<one short sentence>"}"""


def name_list(names):
    tops = {}
    for n in names:
        tops.setdefault(n.split(".")[0], []).append(n)
    return "\n".join(f"{top}: {', '.join(ns)}" for top, ns in tops.items())


def describe(g):
    no_brand = f" ({g['pct_no_brand']:.0f}% of products have no brand)" if g["pct_no_brand"] else ""
    return "\n".join([
        f"Products: {g['products']:,}   events: {g['events']:,}   "
        f"purchases per 1000 views: {g['buys_per_1000_views']:.0f}",
        f"Price (USD): 10% of products below {g['price_p10']}, median {g['price_median']}, "
        f"90% below {g['price_p90']}",
        f"Most common brands: {', '.join(g['brands']) or 'none'}{no_brand}",
        f"Also viewed in the same sessions: {', '.join(g['also_viewed']) or 'nothing'}",
    ])


def ask(env, names, g):
    prompt = (f"EXISTING names ({len(names)}), grouped by first part:\n{name_list(names)}\n\n"
              f"Category to name:\n{describe(g)}")
    body = {"model": env["LLM_MODEL"], "response_format": {"type": "json_object"},
            "messages": [{"role": "system", "content": SYSTEM},
                         {"role": "user", "content": prompt}]}
    for attempt in range(LLM_TRIES):
        try:
            r = requests.post(env["LLM_BASE_URL"].rstrip("/") + "/chat/completions", json=body,
                              headers={"Authorization": f"Bearer {env['LLM_API_KEY']}"}, timeout=120)
            if r.status_code in (429, 500, 502, 503, 504):
                raise RuntimeError(f"HTTP {r.status_code}")
            r.raise_for_status()
            text = r.json()["choices"][0]["message"]["content"] or ""
            answer = json.loads(re.search(r"\{.*\}", text, re.S).group(0))
            closest = answer["closest_existing"].strip().lower()
            if closest not in names:
                raise ValueError(f"'{closest}' is not an existing name")
            new = (answer.get("new_name") or "").strip().lower()
            new = new if new and new not in names else None
            return {"closest_existing": closest, "new_name": new,
                    "category": new or closest, "new": new is not None,
                    "confidence": float(answer.get("confidence", 0)),
                    "reason": answer.get("reason", "")}
        except (requests.RequestException, RuntimeError, AttributeError, ValueError, KeyError) as e:
            if isinstance(e, requests.HTTPError) and r.status_code in (400, 401, 403, 404):
                raise SystemExit(f"API refused the request ({r.status_code}): {r.text[:300]}")
            wait = 2 ** attempt * 5
            print(f"  retry in {wait} s ({e})", flush=True)
            time.sleep(wait)
    raise RuntimeError("no answer after retries")


def run(mode, env, groups, names, sample=None):
    done = set()
    if os.path.exists(ANSWERS):
        done = {(a["mode"], a["category_id"]) for a in map(json.loads, open(ANSWERS))}
    want = [g for g in groups if (g["code"] is not None) == (mode == "test")]
    if sample:
        want = random.Random(0).sample(want, sample)
    want = [g for g in want if (mode, g["category_id"]) not in done]
    print(f"{mode}: {len(want)} groups to ask", flush=True)

    def one(g):
        a = ask(env, names, g)
        row = {"mode": mode, "category_id": g["category_id"], "events": g["events"],
               "products": g["products"], "truth": g["code"], **a}
        with open(ANSWERS, "a") as f:
            f.write(json.dumps(row) + "\n")
        new = f" new: {a['new_name']}" if a["new_name"] else ""
        print(f"  {a['closest_existing']:<45} {a['confidence']:.2f}{new}  "
              f"{'(was ' + g['code'] + ')' if g['code'] else ''}", flush=True)

    with ThreadPoolExecutor(LLM_PARALLEL) as pool:
        list(pool.map(one, want))


def summarise():
    rows = [json.loads(l) for l in open(ANSWERS)]
    test = [r for r in rows if r["mode"] == "test"]
    if test:
        def acc(rs, weight=False, field="closest_existing"):
            w = [r["events"] if weight else 1 for r in rs]
            ok = [r[field] == r["truth"] for r in rs]
            top = [r[field].split(".")[0] == r["truth"].split(".")[0] for r in rs]
            return {"groups": len(rs),
                    "exact_pct": round(100 * sum(a * b for a, b in zip(ok, w)) / sum(w), 1),
                    "same_top_level_pct": round(100 * sum(a * b for a, b in zip(top, w)) / sum(w), 1)}
        report = {"prompt": VERSION,
                  "closest_existing": acc(test), "closest_existing_by_events": acc(test, True),
                  "final_category": acc(test, field="category"),
                  "final_category_by_events": acc(test, True, field="category"),
                  "answered_new_name_pct": round(100 * sum(r["new"] for r in test) / len(test), 1)}
        v1_path = os.path.join(DATA, "llm_answers_v1.jsonl")
        if VERSION != "v1" and os.path.exists(v1_path):
            ids = {r["category_id"] for r in test}
            v1 = [json.loads(l) for l in open(v1_path)]
            v1 = [r for r in v1 if r["mode"] == "test" and r["category_id"] in ids]
            if v1:
                report["v1_on_same_groups"] = acc(v1, field="category")
                report["v1_on_same_groups_by_events"] = acc(v1, True, field="category")
                report["v1_new_name_pct_same_groups"] = round(
                    100 * sum(r["new"] for r in v1) / len(v1), 1)
        for lo in (0.9, 0.7, 0.5):
            sure = [r for r in test if r["confidence"] >= lo]
            if sure:
                report[f"confidence>={lo}"] = acc(sure)
        report["mistakes"] = [f"{r['truth']} -> {r['closest_existing']}"
                              f"{' (new: ' + r['new_name'] + ')' if r['new_name'] else ''}"
                              f" ({r['confidence']:.2f})"
                              for r in sorted(test, key=lambda r: -r["events"])
                              if r["closest_existing"] != r["truth"]]
        os.makedirs(os.path.dirname(ACCURACY), exist_ok=True)
        json.dump(report, open(ACCURACY, "w"), indent=1)
        print(json.dumps({k: v for k, v in report.items() if k != "mistakes"}, indent=1))

    label = [r for r in rows if r["mode"] == "label"]
    if label:
        out = {r["category_id"]: {k: r[k] for k in ("category", "new", "closest_existing",
                                                   "confidence", "reason", "products", "events")}
               for r in label}
        json.dump(out, open(os.path.join(DATA, "labels.json"), "w"), indent=1)
        new = sum(r["new"] for r in label)
        print(f"label: {len(label)} groups named, {new} with a new name, "
              f"{len(label) - new} with an existing one")


def check(env, groups, names):
    print(f"API: {env['LLM_BASE_URL']}   model: {env['LLM_MODEL']}   key: set "
          f"({len(env['LLM_API_KEY'])} characters)")
    g = groups[0]
    t = time.time()
    a = ask(env, names, g)
    print(f"answer in {time.time() - t:.1f} s: {json.dumps(a)}   (true name: {g['code']})")


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "test"
    env = settings()
    groups = json.load(open(os.path.join(DATA, "groups.json")))
    names = sorted({g["code"] for g in groups if g["code"]})
    if mode == "check":
        return check(env, groups, names)
    sample = int(sys.argv[2]) if len(sys.argv) > 2 else None
    for m in (["test", "label"] if mode == "both" else [mode]):
        run(m, env, groups, names, sample if m == "test" else None)
    summarise()


if __name__ == "__main__":
    main()
