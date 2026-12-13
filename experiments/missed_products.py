import os

import numpy as np
import pandas as pd

from config import ANALYSIS_REP, BETA
from experiments import run_experiments as rx
from experiments.explain_results import md
from utils import lsh
B = "Ours (LSH + KG, B)"
METHODS = ["Paper LSH", "LSH ours", "KG only", B]
RECALL_AT = [5, 10, 20, 50, 100]
RANK_BINS = [0, 5, 10, 20, 50, 100, np.inf]
RANK_LABELS = ["top 5 (hit)", "6-10", "11-20", "21-50", "51-100", "> 100"]
MATCHES = ["category + brand + price band", "category + brand", "category + price band"]
LEVELS = MATCHES + ["category only", "new category"]
EXAMPLES = 8


def rank_of(scores, seen, items):
    s = scores.copy()
    s[seen] = -1
    ranks = []
    for i in items:
        if s[i] <= 0:
            ranks.append(np.inf)
        else:
            ranks.append(1 + np.count_nonzero(s > s[i]) + np.count_nonzero(s[:i] == s[i]))
    return np.array(ranks, dtype=float)


def match_level(kg, item, cats, brands, bands):
    if kg.cat[item] not in cats:
        return "new category"
    same_brand, same_band = kg.brand[item] in brands, kg.band[item] in bands
    if same_brand and same_band:
        return MATCHES[0]
    if same_brand:
        return MATCHES[1]
    if same_band:
        return MATCHES[2]
    return "category only"


def collect(d):
    train, test_all, targets = d.split(ANALYSIS_REP)
    kg = d.kg
    kg.fit_behaviour(d.inter[~np.isin(d.inter["u"], test_all)])
    s_paper, s_ours = d.score_matrix(rx.PAPER_WEIGHTING), d.score_matrix(rx.WEIGHTING)

    keys, sigs = d.signatures(d.inter[d.is_eligible[d.inter["u"]]], rx.TOKENS, False, rx.SIGNATURE)
    holdouts = {t: d.holdout(targets[t], t) for t in targets}
    queries = [d.signatures(v, rx.TOKENS, False, rx.SIGNATURE) for v, _ in holdouts.values()]
    nbs = {name: dict(zip(holdouts, rx.neighbour_lists(train, (keys, sigs), queries, c)[0]))
           for name, c in (("paper", rx.NEIGHBOURS), ("ours", rx.CANDIDATES))}

    rows, recommended_by_b = [], {}
    for target, (visible, hidden) in holdouts.items():
        recommended_by_b[target] = set()
        for u, g in visible.groupby("u"):
            items = g["item"].to_numpy()
            seen = np.unique(items)
            w = lsh.action_weights(g["event"].to_numpy(), g["count"].to_numpy(), *rx.WEIGHTINGS[rx.WEIGHTING])
            lsh_ours = lsh.neighbour_scores(s_ours, nbs["ours"][target][u])
            kgs = kg.scores(items, w)
            scores = {"Paper LSH": lsh.neighbour_scores(s_paper, nbs["paper"][target][u]),
                      "LSH ours": lsh_ours,
                      "KG only": kgs,
                      B: rx.normalise(lsh_ours) + BETA * rx.normalise(kgs)}
            b_top = lsh.top_k(scores[B], seen, rx.K)
            recommended_by_b[target].update(b_top.tolist())

            cats = set(kg.cat[seen])
            brands = set(kg.brand[seen]) - {kg.n_brand}
            bands = set(kg.band[seen]) - {kg.n_band}
            hid = np.array(sorted(hidden[u]))
            ranks = {m: rank_of(scores[m], seen, hid) for m in METHODS}
            for j, h in enumerate(hid):
                row = {"target": target, "shopper": d.users[u], "product": d.items[h], "item": h,
                       "label": kg.label[h], "match": match_level(kg, h, cats, brands, bands),
                       "popularity": kg.popularity[h],
                       "neighbours_touched_it": bool(lsh_ours[h] > 0),
                       "b_top5_same_category": int(np.sum(kg.cat[b_top] == kg.cat[h])),
                       "b_top5_min_popularity": kg.popularity[b_top].min() if len(b_top) else np.nan,
                       "b_top5": " | ".join(f"{d.items[i]} {kg.label[i]}" for i in b_top)}
                for m in METHODS:
                    row["rank " + m] = ranks[m][j]
                rows.append(row)
    df = pd.DataFrame(rows)
    df["matches requirements"] = df["match"].isin(MATCHES)
    df["recommended to anyone by B"] = [i in recommended_by_b[t] for t, i in zip(df["target"], df["item"])]
    return df


def pct(x):
    return 100 * np.mean(x) if len(x) else 0.0


def overview(df):
    out = []
    for target, g in df.groupby("target", sort=False):
        row = {"target": target, "hidden products": len(g)}
        for level in LEVELS:
            row[level] = pct(g["match"] == level)
        row["matches requirements (first 3)"] = pct(g["matches requirements"])
        out.append(row)
    return pd.DataFrame(out)


def hit_by_level(df, method):
    t = df.groupby(["target", "match"], sort=False)["rank " + method].apply(lambda r: pct(r <= rx.K))
    return t.unstack()[LEVELS].reset_index()


def where_ranked(df):
    out = []
    for target in df["target"].unique():
        g = df[(df["target"] == target) & df["matches requirements"]]
        for m in METHODS:
            r = g["rank " + m]
            groups = pd.cut(r.replace(np.inf, np.nan), RANK_BINS, labels=RANK_LABELS)
            row = {"target": target, "method": m}
            for label in RANK_LABELS:
                row[label] = pct(groups == label)
            row["not scored"] = pct(np.isinf(r))
            scored = r[np.isfinite(r)]
            row["median rank (scored)"] = f"{scored.median():.0f}" if len(scored) else "—"
            out.append(row)
    return pd.DataFrame(out)


def recall_curve(df):
    out = []
    for target in df["target"].unique():
        g = df[(df["target"] == target) & df["matches requirements"]]
        for m in METHODS:
            row = {"target": target, "method": m}
            for k in RECALL_AT:
                row[f"top {k}"] = pct(g["rank " + m] <= k)
            out.append(row)
    return pd.DataFrame(out)


def why_missed(df):
    out = []
    for target in df["target"].unique():
        g = df[(df["target"] == target) & df["matches requirements"] & (df["rank " + B] > rx.K)]
        out.append({
            "target": target, "missed matching products": len(g),
            "no LSH neighbour touched it": pct(~g["neighbours_touched_it"]),
            "less popular than all 5 recommended": pct(g["popularity"] < g["b_top5_min_popularity"]),
            "lost to products of its own category": pct(g["b_top5_same_category"] > 0),
            "top 5 has none of its category": pct(g["b_top5_same_category"] == 0),
            "B never recommends it to any test shopper": pct(~g["recommended to anyone by B"]),
            "KG only got it in top 5": pct(g["rank KG only"] <= rx.K),
            "LSH ours got it in top 5": pct(g["rank LSH ours"] <= rx.K),
            "median popularity: missed": f"{g['popularity'].median():.0f}",
            "median popularity: weakest recommended": f"{g['b_top5_min_popularity'].median():.0f}",
        })
    t = pd.DataFrame(out).set_index("target")
    for c in t.columns:
        if t[c].dtype.kind == "f":
            t[c] = t[c].map(lambda v: f"{v:.1f}%")
    return t.T.reset_index().rename(columns={"index": "(share of missed matching products)"})


def examples(df):
    g = df[(df["target"] == "paper") & (df["match"] == MATCHES[0]) & (df["rank " + B] > rx.K)
           & (df["rank " + B] <= 20)].head(EXAMPLES)
    lines = []
    for _, r in g.iterrows():
        lines.append(f"* Shopper {r['shopper']}: missed **{r['product']} {r['label']}** (touched by "
                     f"{r['popularity']:.0f} training shoppers) at rank **{r['rank ' + B]:.0f}**. "
                     f"B's top 5 instead: {r['b_top5']}")
    return "\n".join(lines) if lines else "(none)"


def main():
    d = rx.Data()
    df = collect(d)
    df.to_csv(os.path.join(rx.OUT_DIR, "missed_products.csv"), index=False)
    parts = [
        "# Missed products: fit the shopper's profile, but not in the top 5\n",
        f"One repetition (rep {ANALYSIS_REP}) of the main experiment, every hidden product of every test shopper. "
        "A hidden product **matches the shopper's requirements** if its category was visited in the visible "
        "history and its brand or its price band (cheap/mid/premium within the category) was seen too. "
        "Rank = position among all products the shopper had not seen (1 = best); 'not scored' = score 0, "
        f"the method can never recommend it. B = LSH ours + {BETA} × KG. Numbers are % of hidden products.\n",
        "## 1. How many hidden products match the shopper's requirements\n", md(overview(df)),
        f"\n## 2. Share of hidden products that {B} puts in its top 5, by match level\n", md(hit_by_level(df, B)),
        "\n## 3. Matching hidden products: where each method ranked them\n", md(where_ranked(df)),
        "\n## 4. Matching hidden products found within the top K (recall of matching products)\n",
        md(recall_curve(df)),
        f"\n## 5. Why {B} missed matching products (rank > 5)\n",
        "'Popularity' = number of training shoppers who touched the product.\n",
        md(why_missed(df)),
        f"\n## 6. Examples (paper target): category, brand and price band all match, {B} ranked it 6-20\n",
        examples(df),
    ]
    text = "\n".join(parts) + "\n"
    with open(os.path.join(rx.OUT_DIR, "missed_products.md"), "w", encoding="utf-8") as f:
        f.write(text)
    print(text)


if __name__ == "__main__":
    main()
