import duckdb
import numpy as np
import pandas as pd

from data_prep import prepare_amazon as prep
from experiments import run_experiments as rx
from utils import neo4j_kg as kgb
from utils.kg import KG, basket_ids, category_ancestors

DAY = 86_400_000


def test_parsing_first_rating_and_star_levels(tmp_path):
    ratings = pd.DataFrame({
        "user_id": ["bob", "bob", "bob", "ann", "ann", "ann"],
        "parent_asin": ["P1", "P1", "P2", "P3", "P4", "P9"],
        "rating": [2.0, 5.0, 3.0, 4.0, 5.0, 5.0],
        "timestamp": [100, 200, 300, 50, 60, 70],
    })
    path = str(tmp_path / "r.parquet")
    ratings.to_parquet(path)
    products = pd.DataFrame({"product_id": [0, 1, 2, 3], "parent_asin": ["P1", "P2", "P3", "P4"]})
    out = str(tmp_path / "i.parquet")
    prep.write_interactions(duckdb.connect(), path, products, out)
    got = pd.read_parquet(out)
    assert len(got) == 4
    bob_p1 = got[got["product_id"] == 0].iloc[0]
    assert bob_p1["stars"] == 2 and bob_p1["ts"] == 100
    assert dict(zip(got["stars"], got["event"])) == {2: 0, 3: 1, 4: 2, 5: 3}
    assert (got["count"] == 1).all()


def test_category_brand():
    assert prep.category_key("A > B > C", "Main") == "A > B > C"
    assert prep.category_key(None, "Main") == "Main"
    cats, is_a = prep.category_tree(["A > B > C", "A > D"])
    assert set(cats["key"]) == {"A > B > C", "A > B", "A", "A > D"}
    assert set(map(tuple, is_a.to_numpy())) == {("A > B > C", "A > B"), ("A > B", "A"), ("A > D", "A")}
    assert dict(zip(cats["key"], cats["level"]))["A > B"] == "parent"
    assert prep.brand_of(" Spigen ", "Store X") == "spigen"
    assert prep.brand_of(None, "Store X") == "store x"
    assert prep.brand_of("", None) is None


def test_basket_gap_30_and_31_days():
    users = np.array([1, 1, 1, 2])
    times = np.array([0, 30 * DAY, 61 * DAY, 0])
    b = basket_ids(users, times)
    assert b[0] == b[1]
    assert b[2] != b[1]
    assert b[3] not in b[:3]
    shuffled = np.array([2, 0, 3, 1])
    assert (basket_ids(users[shuffled], times[shuffled]) == b[shuffled]).all()


def test_lift():
    rows = [(i, "x") for i in range(30)] + [(i, "y") for i in list(range(20)) + list(range(30, 40))] \
        + [(i, "z") for i in range(40, 100)]
    inter = pd.DataFrame({"user_id": [r[0] for r in rows], "product_id": [r[1] for r in rows], "event_type": "purchase"})
    facts = pd.DataFrame({"product_id": ["x", "y", "z"], "category_key": ["x", "y", "z"]})
    links = kgb.build_category_links(inter, facts)
    assert len(links) == 1
    link = links.iloc[0]
    assert (link["cat_a"], link["cat_b"], link["both"]) == ("x", "y", 20)
    assert link["lift"] == round(20 * 100 / (30 * 30), 3)
    assert link["strength"] == round(1 - 1 / (20 * 100 / (30 * 30)), 3)


def test_holdout_hides_most_recent(monkeypatch):
    monkeypatch.setattr(rx, "RECENT_FIRST", True)
    monkeypatch.setattr(rx, "INTENT_FROM", 2)
    d = rx.Data.__new__(rx.Data)
    d.inter = pd.DataFrame({"u": [0] * 7, "item": range(7), "event": [3, 3, 0, 3, 2, 1, 3], "count": 1,
                            "ts": [1, 2, 3, 4, 5, 6, 7]})
    _, hidden = d.holdout([0], "paper")
    assert hidden[0] == {2, 3, 4, 5, 6}
    _, hidden = d.holdout([0], "intent")
    assert hidden[0] == {0, 1, 3, 4, 6}
    _, hidden = d.holdout([0], "light")
    assert hidden[0] == {6}


def test_kg_scores_when_all_ratings_are_low():
    kg = KG.__new__(KG)
    kg.cat, kg.brand, kg.band = np.array([0, 0, 1]), np.array([0, 1, 1]), np.array([0, 0, 0])
    kg.n_cat, kg.n_brand, kg.n_band = 2, 2, 1
    kg.complements = np.zeros((2, 2))
    kg.pop_weight = np.ones(3)
    kg.ancestors = (None, [])
    s = kg.scores(np.array([0]), np.array([0.0]))
    assert np.isfinite(s).all() and s[1] > s[2]


def test_parent_category_credit():
    cats = ["A > H > Sprays", "A > H > Mousses", "A > H > X > Deep", "A > E > Mascara", "A > E > Eyeliner"]
    kg = KG.__new__(KG)
    kg.cat = np.arange(5)
    kg.brand, kg.n_brand, kg.band, kg.n_band = np.full(5, 1), 1, np.full(5, 1), 1
    kg.n_cat, kg.complements, kg.pop_weight = 5, np.zeros((5, 5)), np.ones(5)
    kg.ancestors = category_ancestors(cats, kg.cat, [0.5, 0.25])
    s = kg.scores(np.array([1]), np.array([1.0]))
    assert list(s) == [0.5, 1.5, 0.25, 0, 0]
    kg.ancestors = category_ancestors(cats, kg.cat, [])
    assert list(kg.scores(np.array([1]), np.array([1.0]))) == [0, 1, 0, 0, 0]
