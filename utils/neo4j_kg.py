import os
import time

import duckdb
import pandas as pd

from config import (COMPLEMENT_MAX_CATEGORIES, COMPLEMENT_MIN_LIFT, COMPLEMENT_MIN_SHOPPERS,
                    NEO4J_BATCH_SIZE, NEO4J_CLEAR_FIRST, NEO4J_URI, NEO4J_USER)

ACTIONS = {"view": ("VIEWED", 1), "cart": ("CARTED", 4), "purchase": ("BOUGHT", 8)}


def read_data(events):
    t0 = time.perf_counter()
    con = duckdb.connect()
    interactions = con.execute(f"""
        SELECT user_id, product_id, event_type, count(*)::INTEGER AS count
        FROM '{events}' GROUP BY ALL
    """).df()
    products = con.execute(f"""
        SELECT product_id,
               any_value(category_code)                   AS category_code,
               mode(nullif(lower(trim(brand)), ''))       AS brand,
               arg_max(price, event_time)                 AS price,
               min(event_time) AS first_seen, max(event_time) AS last_seen, count(*) AS n_events
        FROM '{events}' GROUP BY product_id ORDER BY product_id
    """).df()
    print(f"October: {len(products):,} products, {interactions['user_id'].nunique():,} shoppers, "
          f"{len(interactions):,} interaction rows ({time.perf_counter() - t0:.0f} s)")
    return products, interactions


def build_categories(products):
    levels, is_a = {}, set()
    for code in products["category_code"].unique():
        parts = code.split(".")
        chain = [".".join(parts[:i]) for i in range(len(parts), 0, -1)]
        for key in chain:
            levels.setdefault(key, "parent")
        is_a.update(zip(chain, chain[1:]))
    for code in products["category_code"].unique():
        levels[code] = "category"
    categories = pd.DataFrame({"key": list(levels), "name": list(levels), "level": list(levels.values())})
    is_a = pd.DataFrame(sorted(is_a), columns=["child_key", "parent_key"])
    return categories, is_a


def build_product_facts(products, interactions):
    facts = products[["product_id", "category_code", "brand", "price", "first_seen"]].copy()
    facts = facts.rename(columns={"category_code": "category_key"})

    price = facts["price"].where(facts["price"] > 0)
    rank = price.groupby(facts["category_key"]).rank(pct=True)
    facts["price_band"] = pd.cut(rank, [0, 1 / 3, 2 / 3, 1], labels=["cheap", "mid", "premium"],
                                 include_lowest=True).astype("string")

    facts["shoppers"] = facts["product_id"].map(interactions.groupby("product_id")["user_id"].nunique())
    facts["buyers"] = facts["product_id"].map(
        interactions[interactions["event_type"] == "purchase"].groupby("product_id")["user_id"].nunique())
    facts[["shoppers", "buyers"]] = facts[["shoppers", "buyers"]].fillna(0).astype("int64")
    facts["first_seen"] = pd.to_datetime(facts["first_seen"]).dt.strftime("%Y-%m-%d")
    return facts


def build_category_links(interactions, facts):
    buys = interactions.loc[interactions["event_type"].isin(["cart", "purchase"]), ["user_id", "product_id"]]
    buys = buys.merge(facts[["product_id", "category_key"]], on="product_id")
    shopper_cat = buys[["user_id", "category_key"]].drop_duplicates()
    per_shopper = shopper_cat.groupby("user_id")["category_key"].count()
    shopper_cat = shopper_cat[shopper_cat["user_id"].isin(per_shopper[per_shopper <= COMPLEMENT_MAX_CATEGORIES].index)]

    total = shopper_cat["user_id"].nunique()
    per_cat = shopper_cat.groupby("category_key")["user_id"].count()
    pairs = shopper_cat.merge(shopper_cat, on="user_id")
    pairs = pairs[pairs["category_key_x"] < pairs["category_key_y"]]
    links = pairs.groupby(["category_key_x", "category_key_y"]).size().reset_index(name="both")
    links = links.rename(columns={"category_key_x": "cat_a", "category_key_y": "cat_b"})

    links["shoppers_a"] = links["cat_a"].map(per_cat)
    links["shoppers_b"] = links["cat_b"].map(per_cat)
    links["expected"] = links["shoppers_a"] * links["shoppers_b"] / total
    links["lift"] = links["both"] / links["expected"]
    links["conf_a_to_b"] = links["both"] / links["shoppers_a"]
    links["conf_b_to_a"] = links["both"] / links["shoppers_b"]
    links = links[(links["both"] >= COMPLEMENT_MIN_SHOPPERS) & (links["lift"] >= COMPLEMENT_MIN_LIFT)].copy()
    links["strength"] = 1 - 1 / links["lift"]
    links["source"] = "data"
    print(f"Category links: {len(links):,} (>= {COMPLEMENT_MIN_SHOPPERS} shoppers, lift >= {COMPLEMENT_MIN_LIFT}), "
          f"from {total:,} shoppers who carted or bought")
    links = links.round({"expected": 2, "lift": 3, "strength": 3, "conf_a_to_b": 3, "conf_b_to_a": 3})
    return links.reset_index(drop=True)


def build_load_tables(products, interactions):
    categories, is_a = build_categories(products)
    facts = build_product_facts(products, interactions)
    links = build_category_links(interactions, facts)

    prods = facts
    short = prods["category_key"].str.split(".").str[-1]
    price_text = prods["price"].round(0).astype("Int64").astype("string").fillna("?")
    prods["label"] = prods["product_id"].astype(str) + " " + prods["brand"].fillna("no brand") + " $" + price_text
    prods["band_key"] = prods["category_key"] + "|" + prods["price_band"]
    prods["band_name"] = short + " · " + prods["price_band"]
    products_table = prods[["product_id", "label", "price", "price_band", "brand", "first_seen", "shoppers",
                            "buyers", "category_key", "band_key", "band_name"]]

    weight = interactions["event_type"].map({e: w for e, (_, w) in ACTIONS.items()}).astype("int32")
    actions = pd.DataFrame({
        "shopper_id": interactions["user_id"].to_numpy(),
        "product_id": interactions["product_id"].to_numpy(),
        "action": pd.Categorical(interactions["event_type"].map({e: r for e, (r, _) in ACTIONS.items()})),
        "count": interactions["count"].to_numpy(),
        "weight": (interactions["count"] * weight).to_numpy(),
    })
    shoppers = pd.DataFrame({"shopper_id": sorted(actions["shopper_id"].unique())})
    shoppers["name"] = "shopper " + shoppers["shopper_id"].astype(str)

    return {
        "categories": categories, "is_a": is_a, "products": products_table,
        "category_links": links, "shoppers": shoppers, "actions": actions,
    }


def check_tables(t):
    cat_keys, prod_ids = set(t["categories"]["key"]), set(t["products"]["product_id"])
    problems = []
    if not set(t["products"]["category_key"]) <= cat_keys:
        problems.append("a product points at a category that is not loaded")
    if not (set(t["is_a"]["child_key"]) | set(t["is_a"]["parent_key"])) <= cat_keys:
        problems.append("a parent link points at a missing category")
    if not (set(t["category_links"]["cat_a"]) | set(t["category_links"]["cat_b"])) <= cat_keys:
        problems.append("a category link points at a missing category")
    if t["actions"]["action"].isna().any():
        problems.append("an action has an unknown event type")
    if not t["actions"]["product_id"].isin(prod_ids).all():
        problems.append("an action points at a product that is not loaded")
    shopper_ids = t["shoppers"]["shopper_id"]
    if not t["actions"]["shopper_id"].isin(shopper_ids).all():
        problems.append("an action points at a shopper that is not loaded")
    if not shopper_ids.isin(t["actions"]["shopper_id"]).all():
        problems.append("a shopper has no link to any product")
    if problems:
        raise SystemExit("Table check failed: " + "; ".join(problems))
    print("Table check: every relationship points at a loaded node, every shopper has a product link.")


CONSTRAINTS = [
    "CREATE CONSTRAINT shopper_id IF NOT EXISTS FOR (n:Shopper) REQUIRE n.id IS UNIQUE",
    "CREATE CONSTRAINT product_id IF NOT EXISTS FOR (n:Product) REQUIRE n.id IS UNIQUE",
    "CREATE CONSTRAINT category_key IF NOT EXISTS FOR (n:Category) REQUIRE n.key IS UNIQUE",
    "CREATE CONSTRAINT brand_name IF NOT EXISTS FOR (n:Brand) REQUIRE n.name IS UNIQUE",
    "CREATE CONSTRAINT price_band_key IF NOT EXISTS FOR (n:PriceBand) REQUIRE n.key IS UNIQUE",
]

Q_CATEGORIES = """
UNWIND $rows AS r
MERGE (c:Category {key: r.key})
SET c.name = r.name, c.level = r.level
"""

Q_IS_A = """
UNWIND $rows AS r
MATCH (child:Category {key: r.child_key})
MATCH (parent:Category {key: r.parent_key})
MERGE (child)-[:IS_A]->(parent)
"""

Q_PRODUCTS = """
UNWIND $rows AS r
MERGE (p:Product {id: r.product_id})
SET p.name = r.label, p.price = r.price, p.price_band = r.price_band, p.brand = r.brand,
    p.first_seen = r.first_seen, p.shoppers = r.shoppers, p.buyers = r.buyers
"""

Q_IN_CATEGORY = """
UNWIND $rows AS r
MATCH (p:Product {id: r.product_id})
MATCH (c:Category {key: r.category_key})
MERGE (p)-[:IN_CATEGORY]->(c)
"""

Q_BRANDS = """
UNWIND $rows AS r
MATCH (p:Product {id: r.product_id})
MERGE (b:Brand {name: r.brand})
MERGE (p)-[:HAS_BRAND]->(b)
"""

Q_PRICE_BANDS = """
UNWIND $rows AS r
MATCH (p:Product {id: r.product_id})
MATCH (c:Category {key: r.category_key})
MERGE (pb:PriceBand {key: r.band_key})
SET pb.name = r.band_name, pb.band = r.price_band
MERGE (p)-[:IN_PRICE_BAND]->(pb)
MERGE (pb)-[:BAND_OF]->(c)
"""

Q_LINKS = """
UNWIND $rows AS r
MATCH (a:Category {key: r.cat_a})
MATCH (b:Category {key: r.cat_b})
MERGE (a)-[l:COMPLEMENTS]->(b)
SET l.shoppers = r.both, l.expected = r.expected, l.lift = r.lift, l.strength = r.strength,
    l.conf_a_to_b = r.conf_a_to_b, l.conf_b_to_a = r.conf_b_to_a, l.source = r.source
"""

Q_SHOPPERS = """
UNWIND $rows AS r
{verb} (s:Shopper {{id: r.shopper_id}})
SET s.name = r.name
"""

Q_ACTION = """
UNWIND $rows AS r
MATCH (s:Shopper {{id: r.shopper_id}})
MATCH (p:Product {{id: r.product_id}})
{verb} (s)-[a:{rel}]->(p)
SET a.count = r.count, a.weight = r.weight
"""


def to_rows(df):
    return df.astype(object).where(df.notna(), None).to_dict("records")


def run_batches(driver, query, df, what, database):
    t0, n = time.perf_counter(), len(df)
    for start in range(0, n, NEO4J_BATCH_SIZE):
        driver.execute_query(query, rows=to_rows(df.iloc[start:start + NEO4J_BATCH_SIZE]), database_=database)
        if n > 20 * NEO4J_BATCH_SIZE and (start // NEO4J_BATCH_SIZE) % 100 == 99:
            done = start + NEO4J_BATCH_SIZE
            rate = done / (time.perf_counter() - t0)
            print(f"    {what}: {done:,} / {n:,} ({rate:,.0f} rows/s, ~{(n - done) / rate / 60:.0f} min left)")
    print(f"  {what}: {n:,} ({time.perf_counter() - t0:.0f} s)")


def clear_database(driver, database):
    removed = {"relationships": 0, "nodes": 0}
    for what, query in (("relationships", "MATCH ()-[r]->() WITH r LIMIT 50000 DELETE r RETURN count(*) AS c"),
                        ("nodes", "MATCH (n) WITH n LIMIT 50000 DETACH DELETE n RETURN count(*) AS c")):
        while True:
            records, _, _ = driver.execute_query(query, database_=database)
            removed[what] += records[0]["c"]
            if records[0]["c"] == 0:
                break
    print(f"Cleared the database ({removed['nodes']:,} old nodes, {removed['relationships']:,} relationships removed)")


def neo4j_password():
    password = os.environ.get("NEO4J_PASSWORD")
    if not password:
        raise SystemExit("Set NEO4J_PASSWORD in .env (see README)")
    return password


def load_into_neo4j(t, database, load_shoppers):
    from neo4j import GraphDatabase

    verb = "CREATE" if NEO4J_CLEAR_FIRST else "MERGE"
    with GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, neo4j_password())) as driver:
        driver.verify_connectivity()
        if database != "neo4j":
            driver.execute_query(f"CREATE DATABASE {database} IF NOT EXISTS WAIT",
                                 database_="system")
        if NEO4J_CLEAR_FIRST:
            clear_database(driver, database)
        for q in CONSTRAINTS:
            driver.execute_query(q, database_=database)
        driver.execute_query("CALL db.awaitIndexes(300)", database_=database)

        products = t["products"]
        print("Loading:")
        run_batches(driver, Q_CATEGORIES, t["categories"], "Category nodes", database)
        run_batches(driver, Q_IS_A, t["is_a"], "IS_A", database)
        run_batches(driver, Q_PRODUCTS, products, "Product nodes", database)
        run_batches(driver, Q_IN_CATEGORY, products, "IN_CATEGORY", database)
        run_batches(driver, Q_BRANDS, products.dropna(subset=["brand"]), "HAS_BRAND (+ Brand nodes)", database)
        run_batches(driver, Q_PRICE_BANDS, products.dropna(subset=["price_band"]),
                    "IN_PRICE_BAND (+ PriceBand nodes, BAND_OF)", database)
        run_batches(driver, Q_LINKS, t["category_links"], "COMPLEMENTS", database)
        if load_shoppers:
            run_batches(driver, Q_SHOPPERS.format(verb=verb), t["shoppers"], "Shopper nodes", database)
            for rel in ("BOUGHT", "CARTED", "VIEWED"):
                rows = t["actions"][t["actions"]["action"] == rel].drop(columns="action")
                run_batches(driver, Q_ACTION.format(verb=verb, rel=rel), rows, rel, database)

        nodes, _, _ = driver.execute_query(
            "MATCH (n) RETURN labels(n)[0] AS label, count(*) AS n ORDER BY label", database_=database)
        rels, _, _ = driver.execute_query(
            "MATCH ()-[r]->() RETURN type(r) AS type, count(*) AS n ORDER BY type", database_=database)
        print("In Neo4j now:")
        print("  nodes:        " + ", ".join(f"{r['label']} {r['n']:,}" for r in nodes))
        print("  relationships: " + ", ".join(f"{r['type']} {r['n']:,}" for r in rels))


def write_explore_queries(t, path):
    acts = t["actions"]
    strong = acts[acts["action"].isin(["CARTED", "BOUGHT"])].groupby("shopper_id")["product_id"].nunique()
    readable = strong[(strong >= 5) & (strong <= 15)]
    example = int(readable.index[0]) if len(readable) else int(t["shoppers"]["shopper_id"].iloc[0])
    text = f"""// Paste these one at a time into the Neo4j query tool (Connect -> Query).
// The graph is large (all of October), so every picture query has a LIMIT.

// 0. The map of the whole KG: every node type and every relationship type (one circle per type)
CALL db.schema.visualization();

// 1. A sample with every node and relationship type: shoppers who bought products,
//    the products' category, brand and price band, and the category tree above them
MATCH p1 = (:Shopper)-[:BOUGHT]->(pr:Product)-[:IN_CATEGORY]->(c:Category)
WITH p1, pr, c LIMIT 30
MATCH p2 = (pr)-[:HAS_BRAND|IN_PRICE_BAND]->()
OPTIONAL MATCH p3 = (c)-[:IS_A*1..3]->(:Category)
OPTIONAL MATCH p4 = (pr)-[:IN_PRICE_BAND]->(:PriceBand)-[:BAND_OF]->(c)
RETURN p1, p2, p3, p4;

// 1b. The whole category layer (all 159 categories, tree + complement links): small enough to see in full
MATCH p = (:Category)-[:IS_A|COMPLEMENTS]->(:Category) RETURN p;

// 2. The strongest complement links between categories (click an arrow to see lift)
MATCH (a:Category)-[l:COMPLEMENTS]->(b:Category)
WITH a, l, b ORDER BY l.lift DESC LIMIT 100
RETURN a, l, b;

// 3. The category tree
MATCH p = (:Category)-[:IS_A*1..3]->(:Category) RETURN p LIMIT 300;

// 4. One shopper's world: what they did, and the facts of those products
MATCH (s:Shopper {{id: {example}}})-[a]->(p:Product)-[f]->(x) RETURN s, a, p, f, x;

// 5. What the KG suggests to this shopper: popular products in categories that complement
//    what they carted or bought, that they have not touched yet
MATCH (s:Shopper {{id: {example}}})-[:CARTED|BOUGHT]->(:Product)-[:IN_CATEGORY]->(c:Category)
      -[l:COMPLEMENTS]-(c2:Category)<-[:IN_CATEGORY]-(q:Product)
WHERE NOT (s)-->(q)
RETURN c.name AS from_category, c2.name AS suggested_category, l.lift AS lift,
       q.name AS product, q.buyers AS buyers
ORDER BY l.lift DESC, q.buyers DESC LIMIT 25;

// 6. Best sellers in each category
MATCH (p:Product)-[:IN_CATEGORY]->(c:Category)
WITH c, p ORDER BY p.buyers DESC
WITH c, collect(p.name)[..3] AS top, sum(p.buyers) AS buyers
RETURN c.name, buyers, top ORDER BY buyers DESC LIMIT 50;

// 7. The strongest complement links, as a table
MATCH (a:Category)-[l:COMPLEMENTS]->(b:Category)
RETURN a.name, b.name, l.shoppers, l.lift, l.strength ORDER BY l.lift DESC LIMIT 100;

// 8. How many actions of each type
MATCH (:Shopper)-[r]->(:Product) RETURN type(r) AS action, count(*) AS links, sum(r.count) AS events;
"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
