import gzip
import json
import os
import time

import duckdb
import pandas as pd
import requests

from config import AMAZON_BASE_URL, AMAZON_CATEGORIES, AMAZON_DIR, AMAZON_RAW_DIR, MAX_ITEMS, MIN_ITEMS


def download(url, path):
    size = int(requests.head(url, allow_redirects=True, timeout=30).headers["Content-Length"])
    name = os.path.basename(path)
    for attempt in range(30):
        have = os.path.getsize(path) if os.path.exists(path) else 0
        if have == size:
            print(f"  have {name}", flush=True)
            return
        print(f"  downloading {name}: {have / 1e6:,.0f} of {size / 1e6:,.0f} MB already there", flush=True)
        try:
            with requests.get(url, stream=True, timeout=60,
                              headers={"Range": f"bytes={have}-"} if have else {}) as r:
                r.raise_for_status()
                if have and r.status_code != 206:
                    have = 0
                with open(path, "ab" if have else "wb") as f:
                    for chunk in r.iter_content(1 << 20):
                        f.write(chunk)
        except requests.RequestException as e:
            print(f"    connection broke ({type(e).__name__}), resuming in 10 s", flush=True)
            time.sleep(10)
    raise RuntimeError(f"could not download {url}")


def to_float(x):
    try:
        return float(str(x).replace("$", "").replace(",", ""))
    except (TypeError, ValueError):
        return None


def read_meta(path, source, wanted):
    rows = []
    with gzip.open(path, "rt") as f:
        for line in f:
            p = json.loads(line)
            if p["parent_asin"] not in wanted:
                continue
            details = p.get("details") or {}
            rows.append({
                "parent_asin": p["parent_asin"], "source": source,
                "title": (p.get("title") or "")[:200],
                "main_category": p.get("main_category"),
                "categories": " > ".join(p.get("categories") or []) or None,
                "brand": details.get("Brand") or details.get("brand"),
                "store": p.get("store"),
                "price": to_float(p.get("price")),
                "average_rating": p.get("average_rating"),
                "rating_number": p.get("rating_number"),
                "bought_together": json.dumps(p["bought_together"]) if p.get("bought_together") else None,
            })
    return pd.DataFrame(rows)


def main():
    os.makedirs(AMAZON_RAW_DIR, exist_ok=True)
    os.makedirs(AMAZON_DIR, exist_ok=True)

    files = []
    for c in AMAZON_CATEGORIES:
        path = os.path.join(AMAZON_RAW_DIR, f"{c}.csv.gz")
        download(f"{AMAZON_BASE_URL}/benchmark/5core/rating_only/{c}.csv.gz", path)
        files.append((c, path))
    union = " UNION ALL ".join(
        f"SELECT user_id, parent_asin, rating, timestamp, '{c}' AS source FROM read_csv_auto('{p}')"
        for c, p in files)
    ratings_path = os.path.join(AMAZON_DIR, "ratings.parquet")
    duckdb.sql(f"COPY ({union}) TO '{ratings_path}' (FORMAT parquet)")
    R = f"'{ratings_path}'"
    n_ratings = duckdb.execute(f"SELECT count(*) FROM {R}").fetchall()[0][0]
    print(f"ratings: {n_ratings:,} rows", flush=True)

    products = []
    for c in AMAZON_CATEGORIES:
        path = os.path.join(AMAZON_RAW_DIR, f"meta_{c}.jsonl.gz")
        download(f"{AMAZON_BASE_URL}/raw/meta_categories/meta_{c}.jsonl.gz", path)
        wanted = set(duckdb.sql(f"SELECT DISTINCT parent_asin FROM {R} WHERE source = '{c}'")
                     .df()["parent_asin"])
        t = time.time()
        df = read_meta(path, c, wanted)
        print(f"  {c}: {len(df):,} of {len(wanted):,} rated products have metadata "
              f"({time.time() - t:.0f} s)", flush=True)
        products.append(df)
        os.remove(path)
    products = pd.concat(products, ignore_index=True)
    products.to_parquet(os.path.join(AMAZON_DIR, "products.parquet"), index=False)

    per_user = duckdb.sql(f"""SELECT count(DISTINCT parent_asin) AS items, count(DISTINCT source) AS sources
                              FROM {R} GROUP BY user_id""").df()
    eligible = per_user[(per_user["items"] >= MIN_ITEMS) & (per_user["items"] <= MAX_ITEMS)]
    report = {
        "categories": AMAZON_CATEGORIES,
        "ratings": n_ratings,
        "users": len(per_user),
        "products_rated": duckdb.execute(f"SELECT count(DISTINCT parent_asin) FROM {R}").fetchall()[0][0],
        "products_with_metadata": len(products),
        "ratings_per_source": dict(duckdb.execute(f"SELECT source, count(*) FROM {R} GROUP BY 1").fetchall()),
        "users_in_2plus_categories_pct": round(100 * (per_user["sources"] >= 2).mean(), 1),
        f"users_{MIN_ITEMS}_{MAX_ITEMS}_items": len(eligible),
        f"users_{MIN_ITEMS}_{MAX_ITEMS}_in_2plus_categories_pct": round(100 * (eligible["sources"] >= 2).mean(), 1),
        "products_no_category_path_pct": round(100 * products["categories"].isna().mean(), 1),
        "products_no_brand_pct": round(100 * products["brand"].isna().mean(), 1),
        "products_no_brand_or_store_pct": round(
            100 * (products["brand"].isna() & products["store"].isna()).mean(), 1),
        "products_no_price_pct": round(100 * products["price"].isna().mean(), 1),
        "products_with_bought_together_pct": round(100 * products["bought_together"].notna().mean(), 2),
        "distinct_category_paths": int(products["categories"].nunique()),
    }
    json.dump(report, open(os.path.join(AMAZON_DIR, "report.json"), "w"), indent=1)
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
