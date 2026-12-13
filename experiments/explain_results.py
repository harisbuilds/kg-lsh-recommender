import os

import numpy as np
import pandas as pd

from config import ANALYSIS_REP, BETA
from experiments import run_experiments as rx
from utils import lsh
B = f"LSH + KG (B) β={BETA}"
METHODS = ["Paper LSH", "LSH ours", "KG only", B]


def ap(ranked, hidden):
    hits, total = 0, 0.0
    for i, item in enumerate(ranked, 1):
        if item in hidden:
            hits += 1
            total += hits / i
    return total / rx.K


def per_shopper(d):
    train, test_all, targets = d.split(ANALYSIS_REP)
    d.kg.fit_behaviour(d.inter[~np.isin(d.inter["u"], test_all)])
    s_paper, s_ours = d.score_matrix(rx.PAPER_WEIGHTING), d.score_matrix(rx.WEIGHTING)
    head = np.zeros(d.n_items, bool)
    head[np.argsort(-d.kg.popularity)[: d.n_items // 10]] = True
    phone = d.kg.cat == list(d.kg.categories).index("electronics.smartphone")

    keys, sigs = d.signatures(d.inter[d.is_eligible[d.inter["u"]]], rx.TOKENS, False, rx.SIGNATURE)
    holdouts = {t: d.holdout(targets[t], t) for t in targets}
    queries = [d.signatures(v, rx.TOKENS, False, rx.SIGNATURE) for v, _ in holdouts.values()]
    nbs = {name: dict(zip(holdouts, rx.neighbour_lists(train, (keys, sigs), queries, c)[0]))
           for name, c in (("paper", rx.NEIGHBOURS), ("ours", rx.CANDIDATES))}

    rows = []
    for (target, (visible, hidden)), (qkeys, qsigs) in zip(holdouts.items(), queries):
        qsig = dict(zip(qkeys, qsigs))
        for u, g in visible.groupby("u"):
            seen = np.unique(g["item"].to_numpy())
            w = lsh.action_weights(g["event"].to_numpy(), g["count"].to_numpy(), *rx.WEIGHTINGS[rx.WEIGHTING])
            nb = nbs["ours"][target][u]
            lsh_ours = lsh.neighbour_scores(s_ours, nb)
            kgs = d.kg.scores(g["item"].to_numpy(), w)
            recs = {
                "Paper LSH": lsh.top_k(lsh.neighbour_scores(s_paper, nbs["paper"][target][u]), seen, rx.K),
                "LSH ours": lsh.top_k(lsh_ours, seen, rx.K),
                "KG only": lsh.top_k(kgs, seen, rx.K),
                B: lsh.top_k(rx.normalise(lsh_ours) + BETA * rx.normalise(kgs), seen, rx.K),
            }
            h = hidden[u]
            hid = np.array(sorted(h))
            cats = set(d.kg.cat[seen])
            row = {"target": target, "products": len(seen), "categories": len(cats),
                   "neighbour_similarity": (sigs[np.searchsorted(keys, nb)] == qsig[u]).mean() if len(nb) else 0.0,
                   "hidden_new_category": np.mean([d.kg.cat[i] not in cats for i in hid]),
                   "hidden_popular": head[hid].mean(), "hidden_phone": phone[hid].mean(),
                   "b_hits_from": "+".join(s for s, m in (("LSH", "LSH ours"), ("KG", "KG only"))
                                           if set(recs[B]) & h & set(recs[m])) or "-"}
            for m, r in recs.items():
                row[m] = ap(r, h)
                row[m + " in own categories"] = np.mean([d.kg.cat[i] in cats for i in r]) if len(r) else 0.0
                row[m + " popular"] = head[r].mean() if len(r) else 0.0
                row[m + " phones"] = phone[r].mean() if len(r) else 0.0
            rows.append(row)
    return pd.DataFrame(rows)


def md(df):
    out = df.copy()
    for c in out.columns:
        if out[c].dtype.kind == "f":
            out[c] = out[c].map(lambda v: f"{v:.2f}%")
    lines = ["| " + " | ".join(map(str, out.columns)) + " |", "|" + "---|" * len(out.columns)]
    return "\n".join(lines + ["| " + " | ".join(map(str, r)) + " |" for r in out.itertuples(index=False)])


def by(df, column):
    g = df.groupby(column, observed=True)
    t = g[METHODS].mean() * 100
    t.insert(0, "shoppers", g.size())
    return t.reset_index()


def main():
    d = rx.Data()
    df = per_shopper(d)
    df.to_csv(os.path.join(rx.OUT_DIR, "where_methods_win.csv"), index=False)
    paper = df[df["target"] == "paper"].copy()
    paper["history (products)"] = pd.cut(paper["products"], [9, 14, 24, 49, 99], labels=["10-14", "15-24", "25-49", "50-99"])
    paper["categories visited"] = pd.cut(paper["categories"], [0, 1, 3, 6, 200], labels=["1", "2-3", "4-6", "7+"])
    paper["neighbour similarity"] = pd.qcut(paper["neighbour_similarity"], 4,
                                            labels=["lowest 25%", "2nd", "3rd", "highest 25%"])
    paper["hidden products"] = np.where(paper["hidden_new_category"] > 0, "some in a category not visited",
                                        "all in visited categories")
    paper["hidden popularity"] = pd.cut(paper["hidden_popular"], [-0.01, 0.5, 0.99, 1],
                                        labels=["mostly long tail", "mixed", "all popular"])
    paper["hidden smartphones"] = np.where(paper["hidden_phone"] > 0, "some smartphones", "no smartphones")

    lsh_hit, kg_hit = df["LSH ours"] > 0, df["KG only"] > 0
    df["who hits"] = np.select([lsh_hit & kg_hit, lsh_hit, kg_hit], ["both", "only LSH", "only KG"], "neither")
    who = df.groupby(["target", "who hits"]).size().unstack(fill_value=0)
    who = (100 * who.div(who.sum(axis=1), axis=0)).reset_index()
    src = df[df[B] > 0].groupby(["target", "b_hits_from"]).size().unstack(fill_value=0)
    src = (100 * src.div(src.sum(axis=1), axis=0)).reset_index()

    profile = []
    for m in METHODS:
        profile.append({"method": m, "in shopper's own categories": 100 * paper[m + " in own categories"].mean(),
                        "popular (top 10%)": 100 * paper[m + " popular"].mean(),
                        "smartphones": 100 * paper[m + " phones"].mean()})
    profile.append({"method": "hidden (expected)", "in shopper's own categories": 100 * (1 - paper["hidden_new_category"].mean()),
                    "popular (top 10%)": 100 * paper["hidden_popular"].mean(), "smartphones": 100 * paper["hidden_phone"].mean()})

    overall = df.groupby("target", sort=False)[METHODS].mean().mul(100).reset_index()
    parts = [
        "# Where LSH works and where the KG makes the difference\n",
        f"One repetition (rep {ANALYSIS_REP}) of the main experiment, every test shopper scored separately. "
        "Numbers are AP@5 unless the column says otherwise. 'LSH ours' = log-damped weights + re-rank 50; "
        f"'{B}' = our method. Segment tables use the paper target.\n",
        "## All targets\n", md(overall),
        "\n## By history size\n", md(by(paper, "history (products)")),
        "\n## By number of categories the shopper visited\n", md(by(paper, "categories visited")),
        "\n## By how similar the 10 LSH neighbours are (signature agreement)\n", md(by(paper, "neighbour similarity")),
        "\n## By where the hidden products are\n", md(by(paper, "hidden products")),
        "\n## By popularity of the hidden products\n", md(by(paper, "hidden popularity")),
        "\n## Smartphones or not\n", md(by(paper, "hidden smartphones")),
        "\n## Who gets at least one hit (% of shoppers)\n", md(who),
        f"\n## Where the hits of {B} come from (% of shoppers with a hit)\n",
        "LSH = the hit is also in LSH-only top 5, KG = also in KG-only top 5, - = in neither (only the combination finds it).\n",
        md(src),
        "\n## What each method recommends (% of recommended products, paper target)\n", md(pd.DataFrame(profile)),
    ]
    text = "\n".join(parts) + "\n"
    with open(os.path.join(rx.OUT_DIR, "where_methods_win.md"), "w", encoding="utf-8") as f:
        f.write(text)
    print(text)


if __name__ == "__main__":
    main()
