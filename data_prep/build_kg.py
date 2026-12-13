import os
import sys

from config import DATASET, EVENTS, KG_DIR, KG_SAVE_CSV, NEO4J_DATABASE, NEO4J_LOAD_SHOPPERS
from utils.neo4j_kg import build_load_tables, check_tables, load_into_neo4j, read_data, write_explore_queries


def main(load=True):
    if DATASET == "amazon":
        raise SystemExit("The Amazon KG is built by:  python -m data_prep.prepare_amazon")
    os.makedirs(KG_DIR, exist_ok=True)
    products, interactions = read_data(EVENTS)
    tables = build_load_tables(products, interactions)
    del products, interactions
    check_tables(tables)

    if KG_SAVE_CSV:
        for name, df in tables.items():
            if NEO4J_LOAD_SHOPPERS or name not in ("shoppers", "actions"):
                df.to_csv(os.path.join(KG_DIR, f"{name}.csv"), index=False)
    write_explore_queries(tables, os.path.join(KG_DIR, "explore_kg.cypher"))
    sizes = ", ".join(f"{name} {len(df):,}" for name, df in tables.items())
    print(f"Tables: {sizes}. " + (f"Saved as CSV in {KG_DIR}, " if KG_SAVE_CSV else "")
          + "explore_kg.cypher written.")

    if load:
        load_into_neo4j(tables, NEO4J_DATABASE, NEO4J_LOAD_SHOPPERS)
        print(f"Done. Open Neo4j (Connect -> Query) and try the queries in {KG_DIR}/explore_kg.cypher")


if __name__ == "__main__":
    main(load="--no-neo4j" not in sys.argv)
