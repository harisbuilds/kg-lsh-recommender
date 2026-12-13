import hashlib

import numpy as np
import scipy.sparse as sp
from datasketch import LeanMinHash, MinHashLSHForest

from config import LSH_TREES, MINHASH_SEED

PRIME = np.uint64((1 << 61) - 1)
MAX_HASH = np.uint64((1 << 32) - 1)

VIEW, CART, BUY = 0, 1, 2
PAPER_WEIGHTS = (1, 4, 8)


def token_hash(tokens):
    return np.array([int.from_bytes(hashlib.sha1(t.encode()).digest()[:4], "little") for t in tokens],
                    dtype=np.uint64)


def permutations(n):
    gen = np.random.RandomState(MINHASH_SEED)
    return np.array([(gen.randint(1, PRIME, dtype=np.uint64), gen.randint(0, PRIME, dtype=np.uint64))
                     for _ in range(n)], dtype=np.uint64).T


def minhash(users, hashes, n_perm, users_per_chunk=4000):
    order = np.argsort(users, kind="stable")
    users, hashes = users[order], hashes[order]
    starts = np.flatnonzero(np.r_[True, users[1:] != users[:-1]])
    a, b = permutations(n_perm)
    out = np.empty((len(starts), n_perm), dtype=np.uint32)
    for s in range(0, len(starts), users_per_chunk):
        block = starts[s:s + users_per_chunk]
        end = starts[s + users_per_chunk] if s + users_per_chunk < len(starts) else len(users)
        phv = np.bitwise_and((hashes[block[0]:end, None] * a + b) % PRIME, MAX_HASH)
        out[s:s + len(block)] = np.minimum.reduceat(phv, block - block[0], axis=0)
    return users[starts], out


def lean(signature):
    return LeanMinHash(seed=MINHASH_SEED, hashvalues=signature.astype(np.uint64), scheme="legacy")


def build_forest(keys, signatures):
    forest = MinHashLSHForest(num_perm=signatures.shape[1], l=LSH_TREES)
    for key, sig in zip(keys, signatures):
        forest.add(int(key), lean(sig))
    forest.index()
    return forest


def neighbours(forest, signature, n):
    return forest.query(lean(signature), n)


def rerank(candidates, signature, signatures, n):
    agree = (signatures == signature).mean(axis=1)
    return [candidates[i] for i in np.argsort(-agree, kind="stable")[:n]]


def action_weights(event, count, weights=PAPER_WEIGHTS, repeats="count"):
    w = np.asarray(weights, dtype=np.float32)[event]
    if repeats == "count":
        return w * count
    if repeats == "log":
        return w * (1 + np.log(count))
    return w


def score_matrix(users, items, weights, n_users, n_items):
    return sp.csr_matrix((weights, (users, items)), shape=(n_users, n_items), dtype=np.float32)


def neighbour_scores(scores, rows):
    return np.asarray(scores[rows].sum(axis=0)).ravel()


def top_k(scores, seen, k):
    s = scores.copy()
    s[seen] = 0
    cand = np.flatnonzero(s > 0)
    if len(cand) > k:
        cand = cand[s[cand] >= np.partition(s[cand], -k)[-k]]
    return cand[np.lexsort((cand, -s[cand]))][:k]
