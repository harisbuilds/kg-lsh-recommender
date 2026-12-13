import logging
import time
from pathlib import Path

from lshrec.data import build_tables, save_json, save_table

HERE = Path(__file__).resolve().parent

INPUT_FILES = [HERE / "../../dataset/multi-category-behavioral-events.csv"]
OUT_DIR = HERE / "data/processed/rees46"
CHUNKSIZE = 1_000_000
LOG_LEVEL = "INFO"


def main() -> None:
    logging.basicConfig(level=LOG_LEVEL, format="%(asctime)s %(levelname)s %(message)s")

    names = [Path(p).name for p in INPUT_FILES]
    months = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
              "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12}

    def _order_key(name: str):
        stem = name.split(".")[0]
        year, _, mon = stem.partition("-")
        return (int(year), months[mon.lower()[:3]]) if year.isdigit() and mon.lower()[:3] in months else None

    keys = [_order_key(n) for n in names]
    if all(k is not None for k in keys) and keys != sorted(keys):
        logging.warning("Input files are not in time order (%s); the 'price' column will not be the "
                        "latest price. Put them oldest first.", ", ".join(names))

    t0 = time.perf_counter()
    interactions, products, report = build_tables(INPUT_FILES, chunksize=CHUNKSIZE)
    out = Path(OUT_DIR)
    p_inter = save_table(interactions, out, "interactions")
    p_prod = save_table(products, out, "products")

    summary = {
        "read": report.to_dict(),
        "interaction_rows": len(interactions),
        "users": int(interactions["user_id"].nunique()),
        "products": len(products),
        "missing_category_code_share": round(float(products["category_code"].isna().mean()), 4),
        "missing_brand_share": round(float(products["brand"].isna().mean()), 4),
        "seconds": round(time.perf_counter() - t0, 1),
        "files_written": [str(p_inter), str(p_prod)],
    }
    save_json(summary, out / "prep_report.json")
    logging.info("Done in %.1f s: %s users, %s products, %s interaction rows",
                 summary["seconds"], f"{summary['users']:,}", f"{summary['products']:,}",
                 f"{summary['interaction_rows']:,}")
    logging.info("Products without category_code: %.1f%%, without brand: %.1f%%",
                 100 * summary["missing_category_code_share"], 100 * summary["missing_brand_share"])


if __name__ == "__main__":
    main()
