import json
import os
import time

import duckdb

from config import (DUCKDB_MEMORY_LIMIT, ENRICHED_DIR, LLM_TOP_ALSO_VIEWED, LLM_TOP_BRANDS, MONTH_END, MONTH_START,
                    REES46_COLUMNS, REES46_CSV)

PRODUCTS = os.path.join(ENRICHED_DIR, "products_oct.parquet")
SESSIONS = os.path.join(ENRICHED_DIR, "session_groups.parquet")


def main():
    t = time.time()
    con = duckdb.connect()
    con.execute(f"SET memory_limit = '{DUCKDB_MEMORY_LIMIT}'")
    con.execute("SET preserve_insertion_order = false")

    if not os.path.exists(SESSIONS):
        print("Session x group pairs from the CSV ...", flush=True)
        con.execute(f"""
            COPY (
                SELECT DISTINCT user_session AS session, category_id, category_code
                FROM read_csv('{REES46_CSV}', header = true, columns = {REES46_COLUMNS})
                WHERE event_time >= '{MONTH_START}' AND event_time < '{MONTH_END}'
                  AND user_session IS NOT NULL
            ) TO '{SESSIONS}' (FORMAT parquet)
        """)
    con.execute(f"""
        CREATE TABLE ids AS
        SELECT DISTINCT product_id, category_id
        FROM read_csv('{REES46_CSV}', header = true, columns = {REES46_COLUMNS})
        WHERE event_time >= '{MONTH_START}' AND event_time < '{MONTH_END}'
    """)
    con.execute(f"""
        CREATE TABLE p AS
        SELECT p.* EXCLUDE (category_id), ids.category_id
        FROM '{PRODUCTS}' p JOIN ids USING (product_id)
    """)

    groups = con.execute("""
        SELECT category_id, max(category_code) AS code,
               count(*) AS products, sum(events)::BIGINT AS events,
               round(1000.0 * sum(purchases) / greatest(sum(views), 1)) AS buys_per_1000_views,
               round(quantile_cont(price, 0.1), 2) AS price_p10,
               round(median(price), 2) AS price_median,
               round(quantile_cont(price, 0.9), 2) AS price_p90,
               round(100.0 * count(*) FILTER (brand IS NULL) / count(*)) AS pct_no_brand
        FROM p GROUP BY category_id ORDER BY events DESC
    """).df()
    brands = con.execute(f"""
        SELECT category_id, list(brand ORDER BY n DESC)[1:{LLM_TOP_BRANDS}] AS brands
        FROM (SELECT category_id, brand, count(*) AS n FROM p
              WHERE brand IS NOT NULL GROUP BY 1, 2)
        GROUP BY category_id
    """).df().set_index("category_id")["brands"]

    also = con.execute(f"""
        WITH s AS (SELECT * FROM '{SESSIONS}'),
        pairs AS (
            SELECT a.category_id, b.category_code AS other, count(*) AS sessions
            FROM s a JOIN s b ON a.session = b.session AND a.category_id <> b.category_id
            WHERE b.category_code IS NOT NULL
            GROUP BY 1, 2
        )
        SELECT category_id,
               list(other ORDER BY sessions DESC)[1:{LLM_TOP_ALSO_VIEWED}] AS also_viewed
        FROM pairs GROUP BY category_id
    """).df().set_index("category_id")["also_viewed"]

    out = []
    for g in groups.to_dict("records"):
        gid = g.pop("category_id")
        g["brands"] = list(brands.get(gid, []))
        g["also_viewed"] = list(also.get(gid, []))
        code = g.pop("code")
        code = code if isinstance(code, str) else None
        out.append({"category_id": gid, "code": code, **g})
    with open(os.path.join(ENRICHED_DIR, "groups.json"), "w") as f:
        json.dump(out, f, indent=1, default=float)

    coded = sum(g["code"] is not None for g in out)
    print(f"{len(out)} groups: {coded} with a code (test), {len(out) - coded} without "
          f"(to label) in {time.time() - t:.0f} s")


if __name__ == "__main__":
    main()
