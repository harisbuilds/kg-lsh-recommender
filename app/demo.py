import json
import os
import threading
import time

import numpy as np
import pandas as pd

from config import (BETA, CANDIDATES, DATASET, EVENT_NAMES, K, LIGHT_MAX, LIGHT_MIN, LIST_LEN, LSH_TREES, MAX_ITEMS,
                    MIN_ITEMS, NEIGHBOURS, PAPER_TOKENS, PAPER_WEIGHTING, RESULTS_DIR, SAMPLE, SIGNATURE, TOKENS,
                    WEIGHTING, WEIGHTINGS)
from experiments import run_experiments as rx
from utils import lsh

METHODS = ["Popularity", "Paper LSH", "KG only", "LSH + KG"]
SHOWCASE = 300
SHOWN = 10
TARGETS = {
    "paper": f"Shoppers with {MIN_ITEMS}-{MAX_ITEMS} products. The 5 products they used most are hidden.",
    "intent": f"Shoppers with {MIN_ITEMS}-{MAX_ITEMS} products. Up to 5 products they carted or bought are hidden.",
    "light": f"Shoppers with only {LIGHT_MIN}-{LIGHT_MAX} products. 1 product is hidden.",
}


class Demo:
    def __init__(self):
        self.steps, self.ready, self.error = [], False, None

    def start(self):
        threading.Thread(target=self._load, daemon=True).start()

    def status(self):
        return {"ready": self.ready, "error": self.error, "dataset": DATASET, "sample": SAMPLE,
                "steps": [{"text": s["text"], "seconds": s["seconds"]} for s in self.steps]}

    def _step(self, text):
        now = time.time()
        if self.steps:
            self.steps[-1]["seconds"] = round(now - self.steps[-1]["start"], 1)
        if text:
            self.steps.append({"text": text, "start": now, "seconds": None})

    def _load(self):
        try:
            self._build()
            self._step(None)
            self.ready = True
        except Exception as e:
            self.error = f"{type(e).__name__}: {e}"
            raise

    def _build(self):
        self._step("Loading shopper events with DuckDB and the product catalog from the KG")
        d = self.d = rx.Data()
        kg = d.kg

        self._step("Splitting shoppers into indexed shoppers and test shoppers")
        self.train, test_all, self.targets = d.split(0)
        self.is_train = np.zeros(d.n_users, bool)
        self.is_train[self.train] = True

        self._step("Learning knowledge-graph facts: popularity and categories bought together")
        kg.fit_behaviour(d.inter[~np.isin(d.inter["u"], test_all)])
        self.s_paper, self.s_ours = d.score_matrix(PAPER_WEIGHTING), d.score_matrix(WEIGHTING)
        self.pop = np.asarray(self.s_paper.sum(axis=0) - self.s_paper[test_all].sum(axis=0)).ravel()
        self.by_item = self.s_paper.tocsc()

        cat = kg.catalog
        self.cat_name = cat["category"].fillna("?").astype(str).to_numpy()
        self.brand = cat["brand"].fillna("").astype(str).to_numpy()
        self.price = cat["price"].to_numpy(dtype=float)
        self.band = cat["band"].fillna("").astype(str).str.split("|").str[-1].to_numpy()
        short = pd.Series(self.cat_name).str.split(".").str[-1].str.split(" > ").str[-1]
        self.band_label = (short + " · " + pd.Series(self.band)).to_numpy()
        self.title = cat["label"].fillna("").astype(str).to_numpy()
        self.search_text = pd.Series([f"{c} {b} {t} {i}".lower() for c, b, t, i in
                                      zip(self.cat_name, self.brand, self.title, d.items)])

        self.index = {}
        rows = d.inter[d.is_eligible[d.inter["u"]]]
        for scheme in dict.fromkeys([PAPER_TOKENS, TOKENS]):
            self._step(f"MinHash: {SIGNATURE} numbers for each of {len(d.eligible):,} shoppers")
            keys, sigs = d.signatures(rows, scheme, False, SIGNATURE)
            self._step(f"Building the LSH Forest ({LSH_TREES} trees) over {len(self.train):,} shoppers")
            pos = np.searchsorted(keys, self.train)
            self.index[scheme] = (keys, sigs, lsh.build_forest(keys[pos], sigs[pos]))

        self._step("Hiding test products from the test shoppers")
        self.cases = {}
        for target, users in self.targets.items():
            visible, hidden = d.holdout(users, target)
            groups = dict(tuple(visible.groupby("u")))
            self.cases[target] = {int(u): (groups[u], hidden[u]) for u in users if u in groups}

        self._step(f"Trying all methods on {SHOWCASE} test shoppers per target")
        self.showcase = {}
        for target, cases in self.cases.items():
            out = []
            for u in list(cases)[:SHOWCASE]:
                visible, hidden = cases[u]
                lists = self.recommend(visible, BETA)["lists"]
                out.append({"u": u, "shopper_id": int(d.users[u]), "products": int(visible["item"].nunique()),
                            "hidden": len(hidden), "hits": {m: len(set(lists[m][:K]) & hidden) for m in METHODS}})
            self.showcase[target] = out

        events = d.inter.groupby("event")["count"].sum()
        links = kg.links.sort_values("both", ascending=False)
        self.overview = {
            "dataset": DATASET, "rows": int(d.inter["count"].sum()), "shoppers": int(d.n_users),
            "products": int(d.n_items), "categories": int(kg.n_cat), "brands": int(kg.n_brand),
            "eligible": int(len(d.eligible)), "indexed": int(len(self.train)), "light": int(len(d.light)),
            "events": {EVENT_NAMES[e]: int(n) for e, n in events.items()},
            "links": int(len(links)),
            "top_links": [{"a": self.cat_label(a), "b": self.cat_label(b), "lift": float(lift), "both": int(both)}
                          for a, b, lift, both in links[["cat_a", "cat_b", "lift", "both"]].head(12).itertuples(index=False)],
            "settings": {"signature": SIGNATURE, "trees": LSH_TREES, "candidates": CANDIDATES, "neighbours": NEIGHBOURS,
                         "beta": BETA, "k": K, "list": LIST_LEN,
                         "min_items": MIN_ITEMS, "max_items": MAX_ITEMS},
            "targets": TARGETS, "event_names": EVENT_NAMES, "methods": METHODS,
        }

    def cat_label(self, c):
        return str(self.d.kg.categories[c])

    def product(self, i):
        i = int(i)
        price = self.price[i]
        return {"item": i, "id": str(self.d.items[i]), "category": self.cat_name[i], "brand": self.brand[i],
                "price": None if np.isnan(price) else round(float(price), 2), "band": self.band[i],
                "title": self.title[i] if DATASET == "amazon" else "", "shoppers": int(self.d.kg.popularity[i])}

    def neighbours(self, rows, scheme, n):
        keys, sigs, forest = self.index[scheme]
        sig = self.d.signatures(rows, scheme, False, SIGNATURE)[1][0]
        found = lsh.neighbours(forest, sig, n)
        candidates = len(found)
        if n > NEIGHBOURS and found:
            found = lsh.rerank(found, sig, sigs[np.searchsorted(keys, found)], NEIGHBOURS)
        return np.array(found, dtype=np.int64), sig, candidates

    def recommend(self, rows, beta):
        kg = self.d.kg
        items = rows["item"].to_numpy()
        w = lsh.action_weights(rows["event"].to_numpy(), rows["count"].to_numpy(), *WEIGHTINGS[WEIGHTING])
        seen = np.unique(items)
        t = time.perf_counter()
        nb_ours, sig, candidates = self.neighbours(rows, TOKENS, CANDIDATES)
        search_ms = 1000 * (time.perf_counter() - t)
        nb_paper = self.neighbours(rows, PAPER_TOKENS, NEIGHBOURS)[0]
        t = time.perf_counter()
        lsh_ours = lsh.neighbour_scores(self.s_ours, nb_ours)
        kgs = kg.scores(items, w)
        lsh_part, kg_part = rx.normalise(lsh_ours), beta * rx.normalise(kgs)
        final = lsh.top_k(lsh_part + kg_part, seen, LIST_LEN)
        score_ms = 1000 * (time.perf_counter() - t)
        lists = {"Popularity": lsh.top_k(self.pop, seen, LIST_LEN),
                 "Paper LSH": lsh.top_k(lsh.neighbour_scores(self.s_paper, nb_paper), seen, LIST_LEN),
                 "KG only": lsh.top_k(kgs, seen, LIST_LEN),
                 "LSH + KG": final}
        return {"lists": lists, "items": items, "w": w, "seen": seen, "nb": nb_ours, "sig": sig,
                "candidates": candidates, "lsh_part": lsh_part, "kg_part": kg_part,
                "search_ms": search_ms, "score_ms": score_ms}

    def kg_parts(self, items, w):
        kg = self.d.kg
        w = w / w.sum() if w.sum() > 0 else np.full(len(w), 1 / len(w))
        a_cat = np.bincount(kg.cat[items], w, kg.n_cat)
        a_brand = np.bincount(kg.brand[items], w, kg.n_brand + 1)
        a_band = np.bincount(kg.band[items], w, kg.n_band + 1)
        a_brand[-1] = a_band[-1] = 0
        return a_cat, a_cat @ kg.complements, a_brand, a_band

    def explain(self, rows, hidden, beta):
        d, kg = self.d, self.d.kg
        r = self.recommend(rows, beta)
        hidden = set(int(h) for h in hidden or [])
        items, w = r["items"], r["w"]

        weight = pd.Series(w).groupby(items).sum().sort_values(ascending=False)
        counts = rows.groupby(["item", "event"])["count"].sum()
        history = []
        for i in weight.index:
            p = self.product(i)
            p["actions"] = {EVENT_NAMES[e]: int(n) for e, n in counts.loc[i].items()}
            history.append(p)

        keys, sigs, _ = self.index[TOKENS]
        seen = set(r["seen"].tolist())
        neighbours = []
        for u in r["nb"]:
            sig = sigs[np.searchsorted(keys, u)]
            theirs = set(self.s_ours[u].indices.tolist())
            neighbours.append({
                "shopper_id": str(d.users[u]), "agreement": float((sig == r["sig"]).mean()),
                "bits": "".join("1" if a else "0" for a in sig == r["sig"]),
                "products": len(theirs), "shared": len(theirs & seen),
                "hidden_used": [self.product(h) for h in sorted(theirs & hidden)],
            })

        a_cat, a_comp, a_brand, a_band = self.kg_parts(items, w)
        top_cats = np.argsort(-a_cat)[:6]
        top_cats = top_cats[a_cat[top_cats] > 0]
        links = kg.links[kg.links["cat_a"].isin(top_cats) | kg.links["cat_b"].isin(top_cats)].copy()
        links["mine"] = np.where(links["cat_a"].isin(top_cats), links["cat_a"], links["cat_b"])
        links["other"] = np.where(links["cat_a"].isin(top_cats), links["cat_b"], links["cat_a"])
        links = links[~links["other"].isin(top_cats)]
        links["score"] = a_cat[links["mine"]] * links["strength"]
        links = links.sort_values("score", ascending=False).head(8)
        brand_names = pd.Series(self.brand[items]).groupby(kg.brand[items]).first()
        band_names = pd.Series(self.band_label[items]).groupby(kg.band[items]).first()
        profile = {
            "categories": [{"name": self.cat_label(c), "share": float(a_cat[c])} for c in top_cats],
            "links": [{"from": self.cat_label(a), "to": self.cat_label(b), "lift": float(l), "strength": float(s)}
                      for a, b, l, s in links[["mine", "other", "lift", "strength"]].itertuples(index=False)],
            "brands": [{"name": brand_names[b], "share": float(a_brand[b])} for b in np.argsort(-a_brand)[:5] if a_brand[b] > 0],
            "bands": [{"name": band_names[b], "share": float(a_band[b])} for b in np.argsort(-a_band)[:4] if a_band[b] > 0],
        }

        nb_items = self.s_ours[r["nb"]] if len(r["nb"]) else None
        methods = {}
        for m, ranked in r["lists"].items():
            recs = []
            for i in ranked[:SHOWN]:
                p = self.product(i)
                p["hit"] = int(i) in hidden
                if m == "LSH + KG":
                    c = kg.cat[i]
                    parts = kg.pop_weight[i] * np.array([a_cat[c], a_comp[c], a_brand[kg.brand[i]], a_band[kg.band[i]]])
                    p["why"] = {"lsh": float(r["lsh_part"][i]), "kg": float(r["kg_part"][i]),
                                "neighbours": int(nb_items[:, i].nnz) if nb_items is not None else 0,
                                "kg_parts": dict(zip(["category", "complement", "brand", "price band"],
                                                     (parts / parts.sum() if parts.sum() > 0 else parts).round(3).tolist()))}
                recs.append(p)
            hits = [int(i) in hidden for i in ranked[:K]]
            methods[m] = {"recs": recs, "hits": int(sum(hits)),
                          "ap": float(sum(sum(hits[:n + 1]) / (n + 1) for n, h in enumerate(hits) if h) / K)}

        return {"history": history, "hidden": [self.product(h) for h in sorted(hidden)], "neighbours": neighbours,
                "candidates": r["candidates"], "indexed": int(len(self.train)), "profile": profile,
                "methods": methods, "beta": beta, "k": K,
                "search_ms": round(r["search_ms"], 2), "score_ms": round(r["score_ms"], 2)}

    def shopper(self, target, u, beta):
        visible, hidden = self.cases[target][u]
        out = self.explain(visible, hidden, beta)
        out.update({"target": target, "target_text": TARGETS[target], "shopper_id": str(self.d.users[u]), "u": u})
        return out

    def custom(self, picks, beta):
        rows = pd.DataFrame({"u": 0, "item": [int(p["item"]) for p in picks],
                             "event": [int(p["event"]) for p in picks], "count": 1})
        rows = rows.groupby(["u", "item", "event"], as_index=False)["count"].sum()
        rows[["u", "item"]] = rows[["u", "item"]].astype(np.int32)
        rows["event"] = rows["event"].astype(np.int8)
        return self.explain(rows, [], beta)

    def search(self, query, n=24):
        words = [w for w in query.lower().split() if w]
        if not words:
            return []
        match = np.ones(len(self.search_text), bool)
        for word in words:
            match &= self.search_text.str.contains(word, regex=False).to_numpy()
        found = np.flatnonzero(match)
        found = found[np.argsort(-self.d.kg.popularity[found], kind="stable")][:n]
        return [self.product(i) for i in found]

    def product_page(self, i):
        kg = self.d.kg
        p = self.product(i)
        c = kg.cat[i]
        links = kg.links[(kg.links["cat_a"] == c) | (kg.links["cat_b"] == c)].sort_values("lift", ascending=False)
        p["complements"] = [{"name": self.cat_label(b if a == c else a), "lift": float(l)}
                            for a, b, l in links[["cat_a", "cat_b", "lift"]].head(8).itertuples(index=False)]
        users = self.by_item[:, i].indices
        users = users[self.is_train[users]]
        p["users"] = int(len(users))
        users = users[:3000]
        p["sampled"] = int(len(users))
        together = []
        if len(users):
            counts = np.asarray((self.s_paper[users] > 0).sum(axis=0)).ravel()
            counts[i] = 0
            for j in np.argsort(-counts)[:8]:
                if counts[j] > 0:
                    q = self.product(j)
                    q["share"] = float(counts[j] / len(users))
                    together.append(q)
        p["together"] = together
        return p


def read_results():
    def csv(*parts):
        path = os.path.join(RESULTS_DIR, *parts)
        return pd.read_csv(path).replace({np.nan: None}).to_dict("records") if os.path.exists(path) else []
    out = {"main": {name: csv(name, "main_results.csv") for name in ["rees46", "enriched", "amazon"]},
           "timing": csv("rees46", "timing_study.csv"),
           "scaling": csv("rees46_spark", "scaling_study.csv"),
           "cold_start": csv("rees46", "cold_start_top10", "cold_results.csv")}
    path = os.path.join(RESULTS_DIR, "rees46_spark", "data_stats.json")
    out["data"] = json.load(open(path)) if os.path.exists(path) else {}
    return out
