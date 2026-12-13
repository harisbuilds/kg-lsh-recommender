import logging
from pathlib import Path

from lshrec.data import (
    PAPER_DATASET_STATS,
    dataset_stats,
    filter_behaviour,
    filter_users,
    load_table,
    sample_users,
    save_json,
    save_table,
    select_catalog,
)

HERE = Path(__file__).resolve().parent

DATA_DIR = HERE / "data/processed/rees46"
OUT_DIR = HERE / "data/subsets/paper_like_smartphone"
TOP_PRODUCTS = 1272
CATEGORY_PREFIX = "electronics.smartphone"
MIN_ITEMS = 10
MAX_ITEMS = 100
MIN_CARTS = 2
MAX_VIEWS = 20
SAMPLE_USERS = 4694
SAMPLE_SEED = 0
LOG_LEVEL = "INFO"


def missing_report(products) -> dict:
    p = products.assign(no_code=products["category_code"].isna(), no_brand=products["brand"].isna(),
                        no_price=products["price"].isna() | (products["price"] <= 0))
    per_cat = (p.groupby("category_id")
                .agg(products=("product_id", "size"), category_code=("category_code", "first"),
                     no_code=("no_code", "sum"), no_brand=("no_brand", "sum"), no_price=("no_price", "sum"))
                .sort_values("products", ascending=False)
                .reset_index())
    per_cat["category_id"] = per_cat["category_id"].astype(str)
    return {
        "products": len(p),
        "category_ids": int(p["category_id"].nunique()),
        "category_codes": int(p["category_code"].nunique()),
        "brands": int(p["brand"].nunique()),
        "missing_category_code": int(p["no_code"].sum()),
        "missing_brand": int(p["no_brand"].sum()),
        "missing_or_zero_price": int(p["no_price"].sum()),
        "per_category_id": per_cat.astype(object).where(per_cat.notna(), None).to_dict(orient="records"),
    }


def main() -> None:
    logging.basicConfig(level=LOG_LEVEL, format="%(asctime)s %(levelname)s %(message)s")
    log = logging.getLogger("freeze")

    interactions = load_table(DATA_DIR, "interactions")
    products = load_table(DATA_DIR, "products")
    subset = select_catalog(interactions, products, TOP_PRODUCTS, CATEGORY_PREFIX)
    subset = filter_users(subset, MIN_ITEMS, MAX_ITEMS)
    subset = filter_behaviour(subset, MIN_CARTS, MAX_VIEWS)
    subset = sample_users(subset, SAMPLE_USERS, SAMPLE_SEED)
    sub_products = products[products["product_id"].isin(subset["product_id"].unique())].reset_index(drop=True)

    out = Path(OUT_DIR)
    save_table(subset, out, "interactions")
    save_table(sub_products, out, "products")
    stats = dataset_stats(subset)
    missing = missing_report(sub_products)
    save_json({
        "settings": {"data_dir": str(DATA_DIR), "top_products": TOP_PRODUCTS, "category_prefix": CATEGORY_PREFIX,
                     "min_items": MIN_ITEMS, "max_items": MAX_ITEMS, "min_carts": MIN_CARTS,
                     "max_views": MAX_VIEWS, "sample_users": SAMPLE_USERS, "sample_seed": SAMPLE_SEED},
        "stats": stats,
        "paper": PAPER_DATASET_STATS,
        "missing_attributes": missing,
    }, out / "subset_report.json")

    log.info("Saved %s users, %s items, %s interaction rows to %s", f"{stats['users']:,}", f"{stats['items']:,}",
             f"{len(subset):,}", out)
    log.info("Avg actions per user %s (paper: V 16.5 / C 3.8 / B 1.0)", stats["avg_actions_per_user"])
    log.info("Products: %s in %s category_ids / %s codes / %s brands; missing category_code %s, brand %s, price %s",
             missing["products"], missing["category_ids"], missing["category_codes"], missing["brands"],
             missing["missing_category_code"], missing["missing_brand"], missing["missing_or_zero_price"])


if __name__ == "__main__":
    main()
