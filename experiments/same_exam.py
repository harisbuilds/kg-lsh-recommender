import os
import pickle
import sys

import duckdb
import numpy as np
import pandas as pd

from config import REES46_EVENTS, RESULTS_DIR
from experiments import run_experiments as rx

EXAM = os.path.join(RESULTS_DIR, "rees46", "exam.pkl")
SPLITS = ["val"] + list(range(rx.REPETITIONS))


def export():
    assert rx.DATASET == "rees46", "run export on the original data (no DATASET=enriched)"
    d = rx.Data()
    exam = {}
    for rep in SPLITS:
        _, test_all, targets = d.split(rep)
        hidden = {}
        for t, users in targets.items():
            _, h = d.holdout(users, t)
            hidden[t] = {int(d.users[u]): [int(d.items[i]) for i in items] for u, items in h.items()}
        exam[rep] = {"test_all": d.users[test_all],
                     "targets": {t: d.users[u] for t, u in targets.items()},
                     "hidden": hidden}
    with open(EXAM, "wb") as f:
        pickle.dump(exam, f)
    print(f"Exam saved: {EXAM}")


def run():
    assert rx.DATASET == "enriched", "run with DATASET=enriched"
    with open(EXAM, "rb") as f:
        exam = pickle.load(f)
    d = rx.Data()
    users = lambda ids: np.searchsorted(d.users, ids)
    items = lambda ids: np.searchsorted(d.items, ids)
    current = {}

    def split(rep):
        e = exam[rep]
        current["rep"] = rep
        test_all = users(e["test_all"])
        train = np.setdiff1d(d.eligible, test_all)
        return train, test_all, {t: users(u) for t, u in e["targets"].items()}

    def holdout(target_users, target):
        hidden = {int(users([u])[0]): set(items(i).tolist())
                  for u, i in exam[current["rep"]]["hidden"][target].items()}
        rows = d.inter[d.inter["u"].isin(target_users)]
        pairs = pd.DataFrame([(u, i) for u, s in hidden.items() for i in s], columns=["u", "item"])
        keep = ~pd.MultiIndex.from_frame(rows[["u", "item"]]).isin(pd.MultiIndex.from_frame(pairs))
        return rows[keep], hidden

    d.split, d.holdout = split, holdout
    is_new = describe_extra_history(d, exam, split, holdout)
    out = "same_exam"
    if "--original-products-only" in sys.argv:
        new_items, top_k = np.flatnonzero(is_new), rx.lsh.top_k
        rx.lsh.top_k = lambda scores, seen, k: top_k(scores, np.concatenate([seen, new_items]), k)
        out = "same_exam_original_products"
        print(f"New products may not be recommended ({len(new_items):,} of {d.n_items:,})")
    rx.OUT_DIR = os.path.join(rx.OUT_DIR, out)
    os.makedirs(rx.OUT_DIR, exist_ok=True)
    rx.experiment_main(d)


def describe_extra_history(d, exam, split, holdout):
    original = set(duckdb.sql(f"SELECT DISTINCT product_id FROM '{REES46_EVENTS}'").df()["product_id"])
    is_new = ~np.isin(d.items, list(original))
    _, _, targets = split(0)
    for t, u in targets.items():
        visible, _ = holdout(u, t)
        per_user = visible[["u", "item"]].drop_duplicates()
        per_user = per_user.assign(new=is_new[per_user["item"]]).groupby("u")["new"].agg(["sum", "size"])
        print(f"{t}: {len(u):,} test shoppers, {100 * (per_user['sum'] > 0).mean():.0f}% have products "
              f"from LLM-labelled categories in their visible history; visible products per shopper "
              f"{(per_user['size'] - per_user['sum']).mean():.1f} before -> {per_user['size'].mean():.1f} now")
    return is_new


if __name__ == "__main__":
    {"export": export, "run": run}[sys.argv[1]]()
