import json
import os
import time

import duckdb

from config import DUCKDB_MEMORY_LIMIT, MONTH_END, MONTH_START, REES46_COLUMNS, REES46_CSV, REES46_DIR, REES46_EVENTS

OCTOBER_ROWS = f"""
    SELECT * FROM read_csv('{REES46_CSV}', header = true, columns = {REES46_COLUMNS})
    WHERE event_time >= '{MONTH_START}' AND event_time < '{MONTH_END}'
"""

CLEAN_EVENTS = f"""
    SELECT DISTINCT
        strptime(event_time, '%Y-%m-%d %H:%M:%S UTC') AS event_time,
        event_type, product_id, category_code, brand, price, user_id, user_session
    FROM ({OCTOBER_ROWS})
    WHERE category_code IS NOT NULL
    ORDER BY event_time, user_id, product_id
"""


def main():
    os.makedirs(REES46_DIR, exist_ok=True)
    con = duckdb.connect()
    con.execute(f"SET memory_limit = '{DUCKDB_MEMORY_LIMIT}'")
    out_file = REES46_EVENTS
    start = time.time()

    print("Counting October rows ...")
    october, with_category = con.execute(f"""
        SELECT count(*), count(category_code) FROM ({OCTOBER_ROWS})
    """).fetchone()

    print("Writing the clean events ...")
    con.execute(f"COPY ({CLEAN_EVENTS}) TO '{out_file}' (FORMAT parquet)")

    kept, users, products, categories = con.execute(f"""
        SELECT count(*), count(DISTINCT user_id), count(DISTINCT product_id),
               count(DISTINCT category_code)
        FROM '{out_file}'
    """).fetchone()
    event_types = dict(con.execute(f"""
        SELECT event_type, count(*) FROM '{out_file}' GROUP BY 1 ORDER BY 2 DESC
    """).fetchall())

    report = {
        "source": os.path.basename(REES46_CSV),
        "period": [MONTH_START, MONTH_END],
        "october_rows": october,
        "dropped_no_category_code": october - with_category,
        "dropped_duplicates": with_category - kept,
        "rows_kept": kept,
        "event_types": event_types,
        "users": users,
        "products": products,
        "categories": categories,
        "seconds": round(time.time() - start, 1),
    }
    with open(os.path.join(REES46_DIR, "prep_report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
