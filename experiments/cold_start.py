import os

import numpy as np
import pandas as pd

from config import BETA, COLD_START_NEW_FRACTION, COLD_START_SEED, COLD_START_TOP
from experiments import run_experiments as rx
from utils import lsh


def main():
    rx.K = COLD_START_TOP
    rx.LIST_LEN, rx.RANK_K = COLD_START_TOP, []
    d = rx.Data()
    rng = np.random.default_rng(COLD_START_SEED)
    is_new = np.zeros(d.n_items, bool)
    is_new[rng.choice(d.n_items, round(COLD_START_NEW_FRACTION * d.n_items), replace=False)] = True
    print(f"{is_new.sum():,} of {d.n_items:,} products made new")

    all_rows = d.inter
    train_rows = all_rows[~is_new[all_rows["item"].to_numpy()]]
    d.inter = train_rows
    original_holdout = d.holdout

    def holdout(users, target):
        d.inter = all_rows
        try:
            return original_holdout(users, target)
        finally:
            d.inter = train_rows
    d.holdout = holdout

    original_fit = d.kg.fit_behaviour

    def fit_behaviour(rows):
        original_fit(rows)
        kg = d.kg
        untouched = kg.popularity == 0
        kg.untouched = untouched
        known = pd.DataFrame({"cat": kg.cat, "brand": kg.brand, "w": kg.pop_weight})[~untouched]
        by_brand = known.groupby(["cat", "brand"])["w"].median()
        by_cat = known.groupby("cat")["w"].median()
        new = pd.DataFrame({"cat": kg.cat[untouched], "brand": kg.brand[untouched]})
        w = by_brand.reindex(pd.MultiIndex.from_frame(new)).to_numpy()
        w = np.where(np.isnan(w), by_cat.reindex(new["cat"]).to_numpy(), w)
        borrowed = kg.pop_weight.copy()
        borrowed[untouched] = np.nan_to_num(w)
        kg.new_weights = {"borrowed": borrowed}
    d.kg.fit_behaviour = fit_behaviour

    original_methods = rx.methods_for_user

    def methods_for_user(d_, u, visible_items, w_items, seen, nbs, s_paper, s_ours, pop):
        out = original_methods(d_, u, visible_items, w_items, seen, nbs, s_paper, s_ours, pop)
        kg = d.kg
        lsh_ours = rx.normalise(lsh.neighbour_scores(s_ours, nbs["ours"][u]))
        today = kg.pop_weight
        for name, weights in kg.new_weights.items():
            kg.pop_weight = weights
            kgs = kg.scores(visible_items, w_items)
            kg.pop_weight = today
            b = lsh_ours + BETA * rx.normalise(kgs)
            out[f"KG only, {name}"] = (lsh.top_k(kgs, seen, rx.K), 0.0)
            out[f"B, {name}"] = (lsh.top_k(b, seen, rx.K), 0.0)
            if name == "borrowed":
                b_today = out[f"LSH + KG scoring (B) β={BETA}"][0]
                best_new = lsh.top_k(np.where(kg.untouched, kgs, 0), seen, 1)
                ranked = list(b_today[:rx.K - 1]) + (list(best_new) or list(b_today[rx.K - 1:rx.K]))
                out["B, 1 slot for new"] = (np.array(ranked), 0.0)
        return out
    rx.methods_for_user = methods_for_user

    class Scorer(rx.Scorer):
        def add(self, method, ranked, hidden, seconds=0.0):
            super().add(method, ranked, hidden, seconds)
            r = self.rows[method]
            new_hidden = {i for i in hidden if is_new[i]}
            r.setdefault("new_hidden", []).append(len(new_hidden))
            r.setdefault("new_hits", []).append(len(new_hidden & set(ranked)))
            r.setdefault("new_shown", []).append(int(is_new[np.asarray(ranked, int)].sum()))

        def table(self, n_items):
            t = super().table(n_items)
            for c in ("new_hidden", "new_hits", "new_shown"):
                t[c] = [sum(self.rows[m][c]) for m in t["method"]]
            return t
    rx.Scorer = Scorer

    rx.OUT_DIR = os.path.join(rx.OUT_DIR, "cold_start" if COLD_START_TOP == 5 else f"cold_start_top{COLD_START_TOP}")
    os.makedirs(rx.OUT_DIR, exist_ok=True)
    rx.experiment_main(d)
    summarise()
    if COLD_START_TOP != 5:
        for f in ("main_results.md", "main_results.csv", "main_per_rep.csv", "cold_results.md", "cold_results.csv"):
            path = os.path.join(rx.OUT_DIR, f)
            text = open(path, encoding="utf-8").read().replace("@5", f"@{COLD_START_TOP}")
            text = text.replace("top 5", f"top {COLD_START_TOP}")
            open(path, "w", encoding="utf-8").write(text)


def summarise():
    per_rep = pd.read_csv(os.path.join(rx.OUT_DIR, "main_per_rep.csv"))
    per_rep = per_rep[per_rep["method"].str.contains("Popularity|LSH, our|KG only|scoring \\(B\\)|^B, ")]
    g = per_rep.groupby(["target", "method"], sort=False)
    t = g[["AP@5", "Recall@5", "coverage"]].mean()
    t[f"hidden new found in top {rx.K} (%)"] = (100 * g["new_hits"].sum() / g["new_hidden"].sum()).round(2)
    t[f"new products in top {rx.K} (%)"] = (100 * g["new_shown"].sum() / (rx.K * g["test_users"].sum())).round(2)
    t = t.reset_index()
    t["method"] = t["method"].str.replace(r"LSH \+ KG scoring \(B\) β=.*", "B, today", regex=True)
    t["method"] = t["method"].str.replace("KG only$", "KG only, today", regex=True)
    share = (g["new_hidden"].sum() / g["test_users"].sum()).groupby("target").first()
    rx.save(t, "cold_results", "Cold start: new products (no training shopper touched them)",
            f"{100 * COLD_START_NEW_FRACTION:.0f}% of products made new (seed {COLD_START_SEED}); same test shoppers and hidden products "
            f"as the main run, {rx.REPETITIONS} repetitions, top {rx.K} lists. Weight of a new product: today = 0 (never "
            f"recommended); borrowed = median weight of existing products with the same category + brand. "
            f"1 slot = B's top {rx.K - 1} + the best-matching new product in slot {rx.K}. B = LSH ours + {BETA} x KG. "
            "Hidden new products per test shopper: "
            + ", ".join(f"{k} {v:.2f}" for k, v in share.items()) + ".")


if __name__ == "__main__":
    main()
