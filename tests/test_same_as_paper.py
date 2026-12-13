import os
import sys

import numpy as np
import pandas as pd

from config import ROOT
from utils import lsh

REPRO = os.path.join(ROOT, "paper_reproduction", "rees_lsh_repro")
SUBSET = os.path.join(REPRO, "data/subsets/paper_like_smartphone/interactions.parquet")
sys.path.insert(0, REPRO)

from lshrec.evaluation import hold_out_most_common
from lshrec.recommender import LSHRecommender, build_minhash, build_profiles


def paper_hashes(inter):
    return lsh.token_hash([f"{'VCB'[e]}:{p}" for p, e in zip(inter["product_id"], inter["event"])])


def test_minhash_matches_datasketch():
    inter = pd.read_parquet(SUBSET)
    profiles = build_profiles(inter)
    users, sigs = lsh.minhash(inter["user_id"].to_numpy(), paper_hashes(inter), 150)
    for u, sig in list(zip(users, sigs))[:200]:
        assert np.array_equal(sig, build_minhash(profiles[u].tokens, 150).hashvalues)


def test_recommendations_match_reproduction():
    inter = pd.read_parquet(SUBSET)
    profiles = build_profiles(inter)
    order = np.random.default_rng(0).permutation(sorted(profiles))
    train, test = order[100:550], order[:100]

    rec = LSHRecommender(num_perm=150)
    rec.build_index(train, profiles, m=450)

    items = np.sort(inter["product_id"].unique())
    users = np.sort(inter["user_id"].unique())
    row_of = {u: i for i, u in enumerate(users)}
    scores = lsh.score_matrix(np.searchsorted(users, inter["user_id"]), np.searchsorted(items, inter["product_id"]),
                              lsh.action_weights(inter["event"].to_numpy(), inter["count"].to_numpy()),
                              len(users), len(items))
    keys, sigs = lsh.minhash(inter["user_id"].to_numpy(), paper_hashes(inter), 150)
    sig_of = dict(zip(keys, sigs))
    forest = lsh.build_forest(train, np.array([sig_of[u] for u in train]))

    for u in test:
        h = hold_out_most_common(profiles[u])
        expected = rec.recommend(h.query, 5).items

        q = inter[(inter["user_id"] == u) & ~inter["product_id"].isin(h.hidden)]
        _, qsig = lsh.minhash(q["user_id"].to_numpy(), paper_hashes(q), 150)
        nb = lsh.neighbours(forest, qsig[0], 10)
        s = lsh.neighbour_scores(scores, [row_of[n] for n in nb])
        got = items[lsh.top_k(s, np.searchsorted(items, q["product_id"].unique()), 5)].tolist()
        assert got == expected
