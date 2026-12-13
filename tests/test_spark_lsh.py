import numpy as np

from utils import lsh, spark_lsh


def random_sets(n_users=600, seed=0):
    rng = np.random.default_rng(seed)
    users, hashes = [], []
    for u in range(n_users):
        k = rng.integers(10, 60)
        users += [u] * k
        hashes += list(rng.integers(0, 2**32, k))
    return np.array(users), np.array(hashes, dtype=np.uint64)


def test_signatures_match_numpy():
    users, hashes = random_sets()
    keys, expected = lsh.minhash(users, hashes, 120)
    got_keys, got = spark_lsh.signatures(users, hashes, 120, "test").to_numpy()
    assert np.array_equal(got_keys, keys)
    assert np.array_equal(got, expected)


def test_twins_are_found():
    users, hashes = random_sets(300)
    twin_users = users + 1000
    twin_hashes = hashes.copy()
    users_all = np.concatenate([users, twin_users, twin_users[:300] * 0 + 1000 + np.arange(300)])
    hashes_all = np.concatenate([hashes, twin_hashes, np.arange(300, dtype=np.uint64) + 7])
    full = spark_lsh.signatures(users_all, hashes_all, 200, "test_full")
    query = spark_lsh.signatures(users, hashes, 200, "test_query")
    train = np.arange(1000, 1300)
    for candidates in (10, 50):
        (nbs,), info = spark_lsh.neighbour_lists(train, full, [query], candidates)
        assert info["queries_with_neighbours"] == 1.0
        assert np.mean([nbs[u][0] == u + 1000 for u in range(300)]) > 0.98
