import os

import numpy as np
import pandas as pd

from config import BASKET_GAP_DAYS, KG_DIR, NEO4J_DATABASE, NEO4J_URI, NEO4J_USER, PARENT_CREDIT
from utils import lsh
from utils.neo4j_kg import build_category_links, neo4j_password

CATALOG_QUERY = """
MATCH (p:Product)-[:IN_CATEGORY]->(c:Category)
OPTIONAL MATCH (p)-[:HAS_BRAND]->(b:Brand)
OPTIONAL MATCH (p)-[:IN_PRICE_BAND]->(pb:PriceBand)
RETURN p.id AS product_id, p.name AS label, p.price AS price, c.key AS category, b.name AS brand, pb.key AS band
"""


def read_catalog():
    try:
        from neo4j import GraphDatabase
        with GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, neo4j_password())) as driver:
            records, _, _ = driver.execute_query(CATALOG_QUERY, database_=NEO4J_DATABASE)
        print(f"Catalog read from Neo4j database '{NEO4J_DATABASE}' ({len(records):,} products)")
        return pd.DataFrame([r.data() for r in records])
    except (Exception, SystemExit) as e:
        path = os.path.join(KG_DIR, "products.csv")
        print(f"Neo4j not reachable ({type(e).__name__}); catalog read from {path}")
        df = pd.read_csv(path)
        return df.rename(columns={"category_key": "category", "band_key": "band"})


class KG:
    def __init__(self, product_ids):
        cat = read_catalog().set_index("product_id").reindex(product_ids)
        self.catalog = cat
        self.label = (cat["category"].fillna("?") + " · " + cat["brand"].fillna("no brand") + " · $"
                      + cat["price"].round(0).astype("Int64").astype("string").fillna("?")).to_numpy()
        self.cat, self.categories = pd.factorize(cat["category"])
        self.brand, _ = pd.factorize(cat["brand"])
        self.band, _ = pd.factorize(cat["band"])
        self.n_cat, self.n_brand, self.n_band = self.cat.max() + 1, self.brand.max() + 1, self.band.max() + 1
        self.brand = np.where(self.brand < 0, self.n_brand, self.brand)
        self.band = np.where(self.band < 0, self.n_band, self.band)
        self.ancestors = category_ancestors(self.categories, self.cat, PARENT_CREDIT)
        self.tokens = [
            (np.ones(len(cat), bool), lsh.token_hash("CAT:" + cat["category"].fillna("?"))),
            (cat["brand"].notna().to_numpy(), lsh.token_hash("BR:" + cat["brand"].fillna("?"))),
            (cat["band"].notna().to_numpy(), lsh.token_hash("PB:" + cat["band"].fillna("?"))),
        ]

    def fit_behaviour(self, rows):
        pairs = rows[["u", "item"]].drop_duplicates()
        pop = np.bincount(pairs["item"], minlength=len(self.cat)).astype(np.float32)
        self.popularity = pop
        self.pop_weight = np.log1p(pop) / np.log1p(pop.max())
        if "ts" in rows.columns:
            together = basket_ids(rows["u"].to_numpy(), rows["ts"].to_numpy())
            items, event_type = rows["item"].to_numpy(), "purchase"
        else:
            cb = rows[rows["event"] > 0]
            together, items = cb["u"].to_numpy(), cb["item"].to_numpy()
            event_type = np.where(cb["event"] == lsh.BUY, "purchase", "cart")
        links = build_category_links(
            pd.DataFrame({"user_id": together, "product_id": items, "event_type": event_type}),
            pd.DataFrame({"product_id": np.arange(len(self.cat)), "category_key": self.cat}))
        self.links = links
        comp = np.zeros((self.n_cat, self.n_cat), np.float32)
        comp[links["cat_a"], links["cat_b"]] = links["strength"]
        comp[links["cat_b"], links["cat_a"]] = links["strength"]
        self.complements = comp

    def scores(self, items, weights):
        total = weights.sum()
        w = weights / total if total > 0 else np.full(len(weights), 1 / len(weights))
        a_cat = np.bincount(self.cat[items], w, self.n_cat)
        a_brand = np.bincount(self.brand[items], w, self.n_brand + 1)
        a_band = np.bincount(self.band[items], w, self.n_band + 1)
        a_brand[-1] = a_band[-1] = 0
        a_comp = a_cat @ self.complements
        cat_part = a_cat[self.cat]
        inside, levels = self.ancestors
        if levels:
            a_node = np.append(inside.T @ a_cat, 0.0)
            for weight, anc in levels:
                cat_part = cat_part + weight * a_node[anc]
        return self.pop_weight * (cat_part + a_comp[self.cat] + a_brand[self.brand] + a_band[self.band])


def category_ancestors(categories, cat, credit):
    import scipy.sparse as sp
    names = [str(c) for c in categories]
    sep = " > " if any(" > " in c for c in names) else "."
    parts = [c.split(sep) for c in names]
    nodes, rows, cols = {}, [], []
    for c, p in enumerate(parts):
        for depth in range(2, len(p) + 1):
            rows.append(c)
            cols.append(nodes.setdefault(sep.join(p[:depth]), len(nodes)))
    n = len(nodes)
    inside = sp.csr_matrix((np.ones(len(rows), np.float32), (rows, cols)), shape=(len(names), n))
    levels = []
    for k, weight in enumerate(credit, 1):
        per_cat = np.array([nodes[sep.join(p[:-k])] if len(p) - k >= 2 else n for p in parts] or [n])
        levels.append((weight, np.where(cat >= 0, per_cat[np.maximum(cat, 0)], n)))
    return inside, levels


def basket_ids(users, times_ms, gap_days=BASKET_GAP_DAYS):
    order = np.lexsort((times_ms, users))
    u, t = users[order], times_ms[order]
    new = np.r_[True, (u[1:] != u[:-1]) | (np.diff(t) > gap_days * 86_400_000)]
    ids = np.empty(len(u), np.int64)
    ids[order] = np.cumsum(new) - 1
    return ids
