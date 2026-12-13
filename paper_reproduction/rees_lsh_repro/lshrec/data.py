from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Iterator, Sequence

import numpy as np
import pandas as pd

log = logging.getLogger(__name__)

VISITED, CART_ADDED, BOUGHT = 0, 1, 2
EVENT_CODES = {"view": VISITED, "cart": CART_ADDED, "purchase": BOUGHT}
EVENT_NAMES = {VISITED: "VISITED", CART_ADDED: "CART_ADDED", BOUGHT: "BOUGHT"}

REQUIRED_COLUMNS = [
    "event_time",
    "event_type",
    "product_id",
    "category_id",
    "category_code",
    "brand",
    "price",
    "user_id",
]

_READ_DTYPES = {
    "event_time": str,
    "event_type": "category",
    "product_id": "float64",
    "category_id": str,
    "category_code": "category",
    "brand": "category",
    "price": "float64",
    "user_id": "Int64",
}


@dataclass
class ReadReport:
    files: list[str] = field(default_factory=list)
    rows_read: int = 0
    rows_kept: int = 0
    dropped_missing_ids: int = 0
    dropped_event_types: dict[str, int] = field(default_factory=dict)
    kept_event_types: dict[str, int] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "files": self.files,
            "rows_read": self.rows_read,
            "rows_kept": self.rows_kept,
            "dropped_missing_ids": self.dropped_missing_ids,
            "dropped_event_types": self.dropped_event_types,
            "kept_event_types": self.kept_event_types,
        }


def _check_columns(path: Path) -> None:
    header = pd.read_csv(path, nrows=0).columns.tolist()
    missing = [c for c in REQUIRED_COLUMNS if c not in header]
    if missing:
        raise ValueError(
            f"{path} is missing columns {missing}. Expected the REES46 schema: "
            f"{REQUIRED_COLUMNS} (+ user_session)."
        )


def iter_clean_chunks(
    paths: Sequence[str | Path],
    chunksize: int = 1_000_000,
    report: ReadReport | None = None,
) -> Iterator[pd.DataFrame]:
    report = report if report is not None else ReadReport()
    for path in map(Path, paths):
        if not path.exists():
            raise FileNotFoundError(path)
        _check_columns(path)
        report.files.append(str(path))
        log.info("Reading %s", path)
        reader = pd.read_csv(
            path,
            usecols=REQUIRED_COLUMNS,
            dtype=_READ_DTYPES,
            chunksize=chunksize,
        )
        for chunk in reader:
            report.rows_read += len(chunk)

            etype = chunk["event_type"].astype(str).str.strip().str.lower()
            known = etype.isin(EVENT_CODES.keys())
            if not known.all():
                for name, n in etype[~known].value_counts().items():
                    report.dropped_event_types[name] = report.dropped_event_types.get(name, 0) + int(n)
            chunk = chunk.loc[known].copy()
            chunk["event"] = etype[known].map(EVENT_CODES).astype("int8")

            uid, pid = chunk["user_id"], chunk["product_id"]
            ids_ok = (uid.notna() & pid.notna() & (pid % 1 == 0)).fillna(False).astype(bool)
            report.dropped_missing_ids += int((~ids_ok).sum())
            chunk = chunk.loc[ids_ok]
            chunk["user_id"] = chunk["user_id"].astype("int64")
            chunk["product_id"] = chunk["product_id"].astype("int64")
            chunk["ts"] = pd.to_datetime(chunk["event_time"].str.slice(0, 19), format="%Y-%m-%d %H:%M:%S",
                                         errors="coerce", utc=True)

            for code, n in chunk["event"].value_counts().items():
                name = EVENT_NAMES[int(code)]
                report.kept_event_types[name] = report.kept_event_types.get(name, 0) + int(n)
            report.rows_kept += len(chunk)
            yield chunk


def _compact(parts: list[pd.DataFrame], keys: list[str], agg: dict) -> pd.DataFrame:
    return pd.concat(parts, ignore_index=True).groupby(keys, as_index=False, sort=False).agg(agg)


_PRODUCT_AGG = {
    "category_id": "first",
    "category_code": "first",
    "brand": "first",
    "price": "last",
    "first_seen": "min",
    "last_seen": "max",
    "n_events": "sum",
}


def build_tables(
    paths: Sequence[str | Path],
    chunksize: int = 1_000_000,
    compact_every: int = 8,
) -> tuple[pd.DataFrame, pd.DataFrame, ReadReport]:
    report = ReadReport()
    inter_parts: list[pd.DataFrame] = []
    prod_parts: list[pd.DataFrame] = []

    for i, chunk in enumerate(iter_clean_chunks(paths, chunksize, report), start=1):
        inter = (
            chunk.groupby(["user_id", "product_id", "event"], sort=False)
            .size()
            .rename("count")
            .reset_index()
        )
        inter_parts.append(inter)

        prod = chunk.groupby("product_id", sort=False).agg(
            category_id=("category_id", "first"),
            category_code=("category_code", "first"),
            brand=("brand", "first"),
            price=("price", "last"),
            first_seen=("ts", "min"),
            last_seen=("ts", "max"),
            n_events=("event", "size"),
        ).reset_index()
        prod_parts.append(prod)

        if i % compact_every == 0:
            inter_parts = [_compact(inter_parts, ["user_id", "product_id", "event"], {"count": "sum"})]
            prod_parts = [_compact(prod_parts, ["product_id"], _PRODUCT_AGG)]
            log.info("  %s rows read, %s interaction rows so far", f"{report.rows_read:,}", f"{len(inter_parts[0]):,}")

    if not inter_parts:
        raise ValueError("No usable events were found in the input files.")

    interactions = _compact(inter_parts, ["user_id", "product_id", "event"], {"count": "sum"})
    products = _compact(prod_parts, ["product_id"], _PRODUCT_AGG)

    interactions = interactions.astype({"user_id": "int64", "product_id": "int64", "event": "int8", "count": "int32"})
    interactions = interactions.sort_values(["user_id", "product_id", "event"], ignore_index=True)

    products["category_id"] = pd.to_numeric(products["category_id"], errors="coerce").astype("Int64")
    for col in ("category_code", "brand"):
        products[col] = products[col].astype("string")
    products["n_events"] = products["n_events"].astype("int64")
    products = products.sort_values("product_id", ignore_index=True)
    return interactions, products, report


def _has_pyarrow() -> bool:
    try:
        import pyarrow
    except ImportError:
        return False
    return True


def save_table(df: pd.DataFrame, out_dir: str | Path, name: str) -> Path:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    if _has_pyarrow():
        path = out_dir / f"{name}.parquet"
        df.to_parquet(path, index=False)
    else:
        path = out_dir / f"{name}.pkl"
        df.to_pickle(path)
    return path


def load_table(data_dir: str | Path, name: str) -> pd.DataFrame:
    data_dir = Path(data_dir)
    for ext, reader in ((".parquet", pd.read_parquet), (".pkl", pd.read_pickle)):
        path = data_dir / f"{name}{ext}"
        if path.exists():
            return reader(path)
    raise FileNotFoundError(f"No {name}.parquet or {name}.pkl in {data_dir}. Run prepare_rees46.py first.")


def save_json(obj: dict, path: str | Path) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, default=str)


def select_catalog(
    interactions: pd.DataFrame,
    products: pd.DataFrame | None = None,
    top_products: int | None = None,
    category_prefix: str | None = None,
) -> pd.DataFrame:
    out = interactions
    if category_prefix:
        if products is None:
            raise ValueError("category_prefix needs the products table.")
        codes = products["category_code"].astype("string")
        keep = products.loc[codes.str.startswith(category_prefix, na=False), "product_id"]
        if keep.empty:
            raise ValueError(f"No products have a category_code starting with {category_prefix!r}.")
        out = out[out["product_id"].isin(keep)]
    if top_products:
        users_per_item = out.groupby("product_id")["user_id"].nunique()
        ranked = users_per_item.reset_index(name="n_users").sort_values(
            ["n_users", "product_id"], ascending=[False, True]
        )
        keep = ranked["product_id"].head(top_products)
        out = out[out["product_id"].isin(keep)]
    return out.reset_index(drop=True)


def filter_users(interactions: pd.DataFrame, min_items: int = 10, max_items: int = 100) -> pd.DataFrame:
    if min_items < 1 or max_items <= min_items:
        raise ValueError("Need 1 <= min_items < max_items.")
    n_items = interactions.groupby("user_id")["product_id"].nunique()
    keep = n_items[(n_items >= min_items) & (n_items < max_items)].index
    return interactions[interactions["user_id"].isin(keep)].reset_index(drop=True)


def filter_behaviour(
    interactions: pd.DataFrame, min_carts: int | None = None, max_views: int | None = None
) -> pd.DataFrame:
    if min_carts is None and max_views is None:
        return interactions
    per_event = interactions.pivot_table(index="user_id", columns="event", values="count",
                                         aggfunc="sum", fill_value=0)
    keep = pd.Series(True, index=per_event.index)
    if min_carts is not None:
        keep &= per_event.get(CART_ADDED, 0) >= min_carts
    if max_views is not None:
        keep &= per_event.get(VISITED, 0) <= max_views
    return interactions[interactions["user_id"].isin(keep[keep].index)].reset_index(drop=True)


def sample_users(interactions: pd.DataFrame, n_users: int | None, seed: int = 0) -> pd.DataFrame:
    users = interactions["user_id"].unique()
    if n_users is None or n_users >= len(users):
        return interactions
    rng = np.random.default_rng(seed)
    keep = rng.choice(np.sort(users), size=n_users, replace=False)
    return interactions[interactions["user_id"].isin(keep)].reset_index(drop=True)


def dataset_stats(interactions: pd.DataFrame) -> dict:
    n_users = int(interactions["user_id"].nunique())
    per_event = interactions.groupby("event")["count"].sum()
    avg = {EVENT_NAMES[int(e)]: round(float(per_event.get(e, 0)) / max(n_users, 1), 2) for e in EVENT_NAMES}
    distinct_items = interactions.groupby("user_id")["product_id"].nunique()
    return {
        "users": n_users,
        "items": int(interactions["product_id"].nunique()),
        "avg_actions_per_user": avg,
        "distinct_items_per_user": {
            "mean": round(float(distinct_items.mean()), 2) if n_users else 0.0,
            "median": float(distinct_items.median()) if n_users else 0.0,
        },
    }


PAPER_DATASET_STATS = {
    "users": 4694,
    "items": 1041,
    "avg_actions_per_user": {"VISITED": 16.5, "CART_ADDED": 3.8, "BOUGHT": 1.0},
}


def iter_user_rows(interactions: pd.DataFrame) -> Iterable[tuple[int, np.ndarray, np.ndarray, np.ndarray]]:
    df = interactions.sort_values(["user_id", "product_id", "event"], ignore_index=True)
    users = df["user_id"].to_numpy()
    prods = df["product_id"].to_numpy()
    events = df["event"].to_numpy()
    counts = df["count"].to_numpy()
    if len(users) == 0:
        return
    bounds = np.flatnonzero(np.diff(users)) + 1
    starts = np.concatenate(([0], bounds))
    ends = np.concatenate((bounds, [len(users)]))
    for s, e in zip(starts, ends):
        yield int(users[s]), prods[s:e], events[s:e], counts[s:e]
