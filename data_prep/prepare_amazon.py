import json
import os
import sys
import time

import duckdb
import numpy as np
import pandas as pd

from config import AMAZON_DIR, AMAZON_EVENTS, DUCKDB_MEMORY_LIMIT, KG_DIRS, NEO4J_DATABASES, NEO4J_URI, NEO4J_USER
from utils.kg import basket_ids
from utils.neo4j_kg import build_category_links, load_into_neo4j, neo4j_password, run_batches

RATINGS = os.path.join(AMAZON_DIR, "ratings.parquet")
PRODUCTS = os.path.join(AMAZON_DIR, "products.parquet")
KG_DIR = KG_DIRS["amazon"]
DATABASE = NEO4J_DATABASES["amazon"]


def category_key(path, main_category):
    return path if isinstance(path, str) and path else main_category


def category_tree(keys):
    levels, is_a = {}, set()
    for key in keys:
        parts = key.split(" > ")
        chain = [" > ".join(parts[:i]) for i in range(len(parts), 0, -1)]
        for k in chain:
            levels.setdefault(k, "parent")
        is_a.update(zip(chain, chain[1:]))
    for key in keys:
        levels[key] = "category"
    categories = pd.DataFrame({"key": list(levels), "name": [k.split(" > ")[-1] for k in levels],
                               "level": list(levels.values())})
    return categories, pd.DataFrame(sorted(is_a), columns=["child_key", "parent_key"])


def brand_of(brand, store):
    for b in (brand, store):
        if isinstance(b, str) and b.strip():
            return b.strip().lower()
    return None


def write_interactions(con, ratings_path, products, out):
    con.register("products", products)
    con.execute(f"""
        COPY (
            WITH r AS (
                SELECT user_id AS user, parent_asin, rating, timestamp,
                       row_number() OVER (PARTITION BY user_id, parent_asin ORDER BY timestamp) AS nth
                FROM '{ratings_path}')
            SELECT (dense_rank() OVER (ORDER BY user) - 1)::INTEGER AS user_id, product_id,
                   rating::TINYINT AS stars,
                   CASE WHEN rating <= 2 THEN 0 WHEN rating = 3 THEN 1 WHEN rating = 4 THEN 2 ELSE 3 END::TINYINT AS event,
                   1::INTEGER AS count, timestamp::BIGINT AS ts
            FROM r JOIN products USING (parent_asin)
            WHERE nth = 1
            ORDER BY user_id, ts
        ) TO '{out}' (FORMAT parquet)""")


def main(load=True):
    t0 = time.time()
    con = duckdb.connect()
    con.execute(f"SET memory_limit = '{DUCKDB_MEMORY_LIMIT}'")

    p = pd.read_parquet(PRODUCTS).sort_values("parent_asin").reset_index(drop=True)
    p["product_id"] = np.arange(len(p))
    p["category_key"] = [category_key(a, b) for a, b in zip(p["categories"], p["main_category"])]
    p["brand"] = [brand_of(a, b) for a, b in zip(p["brand"], p["store"])]
    p = p.dropna(subset=["category_key"])
    p[["product_id", "parent_asin", "title", "category_key", "brand", "price"]].to_parquet(
        os.path.join(AMAZON_DIR, "products_kg.parquet"), index=False)

    out = AMAZON_EVENTS
    write_interactions(con, RATINGS, p[["product_id", "parent_asin"]], out)
    inter = con.execute(f"SELECT user_id, product_id, stars, ts FROM '{out}'").df()
    n_raw = con.execute(f"SELECT count(*) FROM '{RATINGS}'").fetchall()[0][0]
    print(f"interactions: {len(inter):,} rows ({n_raw - len(inter):,} repeated ratings dropped), "
          f"{inter['user_id'].nunique():,} shoppers, {inter['product_id'].nunique():,} products "
          f"({time.time() - t0:.0f} s)", flush=True)

    categories, is_a = category_tree(p["category_key"].unique())
    first = inter.groupby("product_id")["ts"].min()
    shoppers = inter.groupby("product_id").size()
    liked = inter[inter["stars"] >= 4].groupby("product_id").size()
    facts = p[["product_id", "parent_asin", "title", "category_key", "brand", "price"]].copy()
    price = facts["price"].where(facts["price"] > 0)
    rank = price.groupby(facts["category_key"]).rank(pct=True)
    facts["price_band"] = pd.cut(rank, [0, 1 / 3, 2 / 3, 1], labels=["cheap", "mid", "premium"],
                                 include_lowest=True).astype("string")
    facts["first_seen"] = pd.to_datetime(facts["product_id"].map(first), unit="ms").dt.strftime("%Y-%m-%d")
    facts["shoppers"] = facts["product_id"].map(shoppers).fillna(0).astype("int64")
    facts["buyers"] = facts["product_id"].map(liked).fillna(0).astype("int64")
    facts["label"] = facts["title"].fillna("").str.slice(0, 80)
    facts["band_key"] = facts["category_key"] + "|" + facts["price_band"]
    facts["band_name"] = facts["category_key"].str.split(" > ").str[-1] + " · " + facts["price_band"]

    baskets = basket_ids(inter["user_id"].to_numpy(), inter["ts"].to_numpy())
    print(f"baskets (new basket after > 30 days): {baskets.max() + 1:,} for {len(inter):,} ratings", flush=True)
    links = build_category_links(
        pd.DataFrame({"user_id": baskets, "product_id": inter["product_id"].to_numpy(), "event_type": "purchase"}),
        facts[["product_id", "category_key"]])
    del inter, baskets

    tables = {"categories": categories, "is_a": is_a,
              "products": facts[["product_id", "parent_asin", "label", "price", "price_band", "brand", "first_seen",
                                 "shoppers", "buyers", "category_key", "band_key", "band_name"]],
              "category_links": links}
    keys = set(categories["key"])
    assert set(facts["category_key"]) <= keys and set(links["cat_a"]) | set(links["cat_b"]) <= keys
    assert set(is_a["child_key"]) | set(is_a["parent_key"]) <= keys
    os.makedirs(KG_DIR, exist_ok=True)
    for name, df in tables.items():
        df.to_csv(os.path.join(KG_DIR, f"{name}.csv"), index=False)
    report = {
        "products": len(facts), "categories_own": int((categories["level"] == "category").sum()),
        "categories_with_parents": len(categories), "is_a": len(is_a),
        "products_from_main_category": int(p["categories"].isna().sum()),
        "brands": int(facts["brand"].nunique()), "products_no_brand": int(facts["brand"].isna().sum()),
        "products_with_price_band": int(facts["price_band"].notna().sum()),
        "complements": len(links), "seconds": round(time.time() - t0),
    }
    json.dump(report, open(os.path.join(AMAZON_DIR, "kg_report.json"), "w"), indent=1)
    print(json.dumps(report, indent=1), flush=True)

    if load:
        load_into_neo4j(tables, DATABASE, load_shoppers=False)
        from neo4j import GraphDatabase
        with GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, neo4j_password())) as driver:
            run_batches(driver, "UNWIND $rows AS r MATCH (p:Product {id: r.product_id}) SET p.asin = r.parent_asin",
                        facts[["product_id", "parent_asin"]], "Product.asin", DATABASE)
    print(f"done in {(time.time() - t0) / 60:.1f} min")


if __name__ == "__main__":
    main(load="--no-neo4j" not in sys.argv)
