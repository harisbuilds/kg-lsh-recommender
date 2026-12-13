from __future__ import annotations

import pandas as pd
import pytest

from lshrec.data import BOUGHT, CART_ADDED, VISITED, build_tables, filter_behaviour, filter_users
from lshrec.evaluation import average_precision_at_n, hold_out_most_common, precision_at_k, recall_of
from lshrec.recommender import LSHRecommender, UserProfile, build_profiles


def _profile(uid, actions):
    return UserProfile.from_actions(uid, actions)


def test_tokens_use_action_prefix_and_are_a_set():
    p = _profile(1, [(10, VISITED, 5), (10, CART_ADDED, 1), (11, BOUGHT, 2)])
    assert p.tokens == ("B:11", "C:10", "V:10")


def test_scores_follow_paper_weights():
    p = _profile(1, [(1, VISITED, 5), (2, VISITED, 1), (2, CART_ADDED, 1), (3, BOUGHT, 1)])
    assert p.scores == {1: 5.0, 2: 5.0, 3: 8.0}


def test_paper_figure2_example_recommends_p3():
    profiles = {
        1: _profile(1, [(1, VISITED, 1), (2, VISITED, 1), (2, CART_ADDED, 1)]),
        2: _profile(2, [(1, VISITED, 1), (2, VISITED, 1), (2, CART_ADDED, 1), (3, VISITED, 1), (3, BOUGHT, 1)]),
        3: _profile(3, [(4, VISITED, 1), (5, VISITED, 1)]),
    }
    rec = LSHRecommender(num_perm=128)
    rec.build_index([2, 3], profiles, m=2)
    out = rec.recommend(profiles[1], k=1)
    assert out.items == [3]
    assert 2 in out.neighbours


def test_seen_items_are_never_recommended():
    profiles = {u: _profile(u, [(i, VISITED, 1) for i in range(u, u + 12)]) for u in range(1, 30)}
    rec = LSHRecommender(num_perm=64)
    rec.build_index(range(2, 30), profiles, m=20)
    out = rec.recommend(profiles[1], k=5)
    assert not set(out.items) & profiles[1].items


def test_build_index_stops_at_m():
    profiles = {u: _profile(u, [(u, VISITED, 1), (u + 1, VISITED, 1)]) for u in range(100)}
    rec = LSHRecommender(num_perm=32)
    rec.build_index(range(100), profiles, m=7)
    assert len(rec.indexed) == 7


def test_holdout_removes_most_common_items():
    p = _profile(1, [(i, VISITED, c) for i, c in zip(range(1, 9), [9, 1, 8, 1, 7, 6, 5, 1])])
    h = hold_out_most_common(p, 5)
    assert h.hidden == {1, 3, 5, 6, 7}
    assert h.query.items == {2, 4, 8}
    with pytest.raises(ValueError):
        hold_out_most_common(_profile(2, [(1, VISITED, 1)] * 1), 5)


def test_metrics():
    ranked = [1, 9, 2, 8, 7]
    rel = {1, 2, 3, 4, 5}
    assert precision_at_k(ranked, rel, 5) == pytest.approx(0.4)
    assert recall_of(ranked, rel) == pytest.approx(0.4)
    assert average_precision_at_n(ranked, rel, 5) == pytest.approx((1 + 2 / 3) / 5)
    assert average_precision_at_n([], rel, 5) == 0.0
    assert average_precision_at_n([1, 2, 3, 4, 5], rel, 5) == pytest.approx(1.0)


def test_build_tables_reads_chunks_and_drops_unknown_events(tmp_path):
    csv = tmp_path / "ev.csv"
    pd.DataFrame({
        "event_time": ["2019-10-01 00:00:01 UTC", "2019-10-01 00:00:02 UTC", "2019-10-02 00:00:00 UTC",
                       "2019-10-03 00:00:00 UTC", "2019-10-04 00:00:00 UTC", "2019-10-05 00:00:00 UTC"],
        "event_type": ["view", "view", "cart", "remove_from_cart", "purchase", "view"],
        "product_id": [10, 10, 10, 10, 11, 11],
        "category_id": [2053013555631882655, 2053013555631882655, 2053013555631882655,
                        2053013555631882655, 2232732093077520756, 2232732093077520756],
        "category_code": [None, "electronics.smartphone", None, None, None, None],
        "brand": ["acme", None, "acme", "acme", None, None],
        "price": [10.0, 12.0, 12.0, 12.0, 3.0, 3.0],
        "user_id": [1, 1, 1, 1, 2, None],
        "user_session": ["s"] * 6,
    }).to_csv(csv, index=False)
    inter, prods, rep = build_tables([csv], chunksize=2, compact_every=1)
    assert rep.dropped_event_types == {"remove_from_cart": 1}
    assert rep.dropped_missing_ids == 1
    assert prods.set_index("product_id").loc[10, "category_id"] == 2053013555631882655
    got = {(r.user_id, r.product_id, r.event): r.count for r in inter.itertuples()}
    assert got == {(1, 10, VISITED): 2, (1, 10, CART_ADDED): 1, (2, 11, BOUGHT): 1}
    p10 = prods.set_index("product_id").loc[10]
    assert p10.category_code == "electronics.smartphone"
    assert p10.price == 12.0
    assert p10.first_seen == pd.Timestamp("2019-10-01 00:00:01", tz="UTC")
    assert p10.last_seen == pd.Timestamp("2019-10-02 00:00:00", tz="UTC")


def test_build_tables_keeps_large_user_ids_exact(tmp_path):
    csv = tmp_path / "ev.csv"
    pd.DataFrame({
        "event_time": ["2020-09-24 11:57:06 UTC", "2020-09-24 11:57:07 UTC"],
        "event_type": ["view", "view"],
        "product_id": [10, 10],
        "category_id": [2144415922528452715, 2144415922528452715],
        "category_code": [None, None],
        "brand": [None, None],
        "price": [1.0, 1.0],
        "user_id": [1515915625519388267, 1515915625519388268],
        "user_session": ["s", "t"],
    }).to_csv(csv, index=False)
    inter, _, _ = build_tables([csv])
    assert sorted(inter["user_id"].tolist()) == [1515915625519388267, 1515915625519388268]


def test_filter_users_bounds():
    rows = [(1, i, VISITED, 1) for i in range(10)] + [(2, i, VISITED, 1) for i in range(9)] \
        + [(3, i, VISITED, 1) for i in range(100)]
    df = pd.DataFrame(rows, columns=["user_id", "product_id", "event", "count"])
    kept = filter_users(df, 10, 100)["user_id"].unique().tolist()
    assert kept == [1]
    assert set(build_profiles(df)) == {1, 2, 3}


def test_filter_behaviour_bounds():
    rows = [(1, 1, VISITED, 20), (1, 1, CART_ADDED, 2),
            (2, 1, VISITED, 21), (2, 1, CART_ADDED, 2),
            (3, 1, VISITED, 5), (3, 1, CART_ADDED, 1),
            (4, 1, VISITED, 3), (4, 2, BOUGHT, 1)]
    df = pd.DataFrame(rows, columns=["user_id", "product_id", "event", "count"])
    assert filter_behaviour(df, 2, 20)["user_id"].unique().tolist() == [1]
    assert filter_behaviour(df, None, 20)["user_id"].unique().tolist() == [1, 3, 4]
    assert filter_behaviour(df, None, None) is df
