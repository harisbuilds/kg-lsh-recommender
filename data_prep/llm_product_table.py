import json
import os
import time

import duckdb

from config import (DUCKDB_MEMORY_LIMIT, ENRICHED_DIR, MONTH_END, MONTH_START, REES46_COLUMNS, REES46_CSV,
                    REES46_EVENTS)

CLEAN = REES46_EVENTS
MISSING = os.path.join(ENRICHED_DIR, "events_oct_missing.parquet")
PRODUCTS = os.path.join(ENRICHED_DIR, "products_oct.parquet")


def main():
    t = time.time()
    os.makedirs(ENRICHED_DIR, exist_ok=True)
    con = duckdb.connect()
    con.execute(f"SET memory_limit = '{DUCKDB_MEMORY_LIMIT}'")
    con.execute("SET preserve_insertion_order = false")

    if not os.path.exists(MISSING):
        print("Reading the CSV once: October rows without a category_code ...", flush=True)
        con.execute(f"""
            COPY (
                SELECT DISTINCT
                    strptime(event_time, '%Y-%m-%d %H:%M:%S UTC') AS event_time,
                    event_type, product_id, category_id, brand, price, user_id, user_session
                FROM read_csv('{REES46_CSV}', header = true, columns = {REES46_COLUMNS})
                WHERE event_time >= '{MONTH_START}' AND event_time < '{MONTH_END}'
                  AND category_code IS NULL
            ) TO '{MISSING}' (FORMAT parquet)
        """)

    print("Product table ...", flush=True)
    both = f"""
        SELECT product_id, NULL AS category_id, category_code, brand, price, event_type, user_id
        FROM '{CLEAN}'
        UNION ALL
        SELECT product_id, category_id, NULL, brand, price, event_type, user_id FROM '{MISSING}'
    """
    con.execute(f"""
        COPY (
            SELECT product_id,
                   max(category_id)   AS category_id,
                   max(category_code) AS category_code,
                   max(brand)         AS brand,
                   round(median(price), 2) AS price,
                   count(*)                                  AS events,
                   count(*) FILTER (event_type = 'view')     AS views,
                   count(*) FILTER (event_type = 'cart')     AS carts,
                   count(*) FILTER (event_type = 'purchase') AS purchases,
                   count(DISTINCT user_id)                   AS shoppers
            FROM ({both}) GROUP BY product_id
        ) TO '{PRODUCTS}' (FORMAT parquet)
    """)

    p = con.execute(f"""
        SELECT count(*), count(*) FILTER (category_code IS NULL),
               sum(events), sum(events) FILTER (category_code IS NULL),
               count(DISTINCT category_code),
               count(DISTINCT category_id),
               count(*) FILTER (category_code IS NULL AND brand IS NULL),
               count(*) FILTER (category_code IS NULL AND category_id IS NULL)
        FROM '{PRODUCTS}'
    """).fetchone()
    shoppers = con.execute(f"""
        WITH coded AS (SELECT DISTINCT user_id FROM '{CLEAN}'),
             missing AS (SELECT DISTINCT user_id FROM '{MISSING}')
        SELECT (SELECT count(*) FROM coded), (SELECT count(*) FROM missing),
               (SELECT count(*) FROM missing WHERE user_id NOT IN (SELECT user_id FROM coded))
    """).fetchone()

    report = {
        "products": p[0], "products_missing": p[1],
        "products_missing_without_brand": p[6],
        "events": p[2], "events_missing": p[3],
        "categories": p[4], "category_ids_of_missing_products": p[5],
        "shoppers_with_code": shoppers[0], "shoppers_with_missing": shoppers[1],
        "shoppers_only_missing": shoppers[2],
        "seconds": round(time.time() - t, 1),
    }
    with open(os.path.join(ENRICHED_DIR, "missing_report.json"), "w") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
