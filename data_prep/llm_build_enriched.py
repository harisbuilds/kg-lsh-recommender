import json
import os
import sys

import duckdb
import pandas as pd

from config import DUCKDB_MEMORY_LIMIT, ENRICHED_DIR, ENRICHED_EVENTS, LLM_MIN_CONFIDENCE, REES46_EVENTS

DATA = ENRICHED_DIR
CLEAN = REES46_EVENTS
MISSING = os.path.join(DATA, "events_oct_missing.parquet")
NEW_NAMES = "--existing-only" not in sys.argv
OUT = ENRICHED_EVENTS if NEW_NAMES else os.path.join(DATA, "events_oct_enriched_existing.parquet")


def main():
    labels = json.load(open(os.path.join(DATA, "labels.json")))
    rows = []
    for gid, v in labels.items():
        if NEW_NAMES and v["new"]:
            rows.append({"category_id": gid, "category_code": v["category"]})
        elif v["confidence"] >= LLM_MIN_CONFIDENCE:
            rows.append({"category_id": gid, "category_code": v["closest_existing"]})
    use = pd.DataFrame(rows)
    con = duckdb.connect()
    con.execute(f"SET memory_limit = '{DUCKDB_MEMORY_LIMIT}'")
    con.register("use", use)
    con.execute(f"""
        COPY (
            SELECT event_time, event_type, product_id, category_code, brand, price, user_id, user_session
            FROM '{CLEAN}'
            UNION ALL
            SELECT m.event_time, m.event_type, m.product_id, u.category_code, m.brand, m.price,
                   m.user_id, m.user_session
            FROM '{MISSING}' m JOIN use u USING (category_id)
            ORDER BY event_time, user_id, product_id
        ) TO '{OUT}' (FORMAT parquet)
    """)

    def counts(path):
        return con.execute(f"""SELECT count(*), count(DISTINCT user_id), count(DISTINCT product_id),
                                      count(DISTINCT category_code) FROM '{path}'""").fetchone()
    before, after = counts(CLEAN), counts(OUT)
    keys = ["rows", "shoppers", "products", "categories"]
    report = {"min_confidence": LLM_MIN_CONFIDENCE, "new_names_allowed": NEW_NAMES,
              "groups_used": len(use), "groups_labelled": len(labels),
              "before": dict(zip(keys, before)), "after": dict(zip(keys, after)),
              "added": {k: a - b for k, a, b in zip(keys, after, before)}}
    name = "enriched_report.json" if NEW_NAMES else "enriched_existing_report.json"
    json.dump(report, open(os.path.join(DATA, name), "w"), indent=1)
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
