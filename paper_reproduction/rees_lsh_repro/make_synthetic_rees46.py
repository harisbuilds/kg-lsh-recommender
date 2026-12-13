from __future__ import annotations

import csv
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

OUT_FILE = HERE / "data/raw/synthetic-2019-Oct.csv"
N_USERS = 30_000
N_PRODUCTS = 3_000
SEED = 7

CATEGORY_CODES = [
    "electronics.smartphone", "electronics.audio.headphone", "electronics.video.tv",
    "electronics.clocks", "electronics.tablet", "computers.notebook", "computers.desktop",
    "computers.components.cpu", "computers.components.motherboard", "computers.peripherals.mouse",
    "appliances.kitchen.refrigerators", "appliances.kitchen.washer", "appliances.environment.vacuum",
    "appliances.kitchen.kettle", "apparel.shoes", "apparel.shoes.keds", "furniture.living_room.sofa",
    "furniture.bedroom.bed", "kids.toys", "sport.bicycle", "auto.accessories.player",
    "construction.tools.drill", "accessories.bag", "country_yard.cultivator",
]


def main() -> None:
    rng = np.random.default_rng(SEED)

    n_cat = len(CATEGORY_CODES)
    cat_ids = rng.integers(2_053_013_552_000_000_000, 2_232_732_100_000_000_000, size=n_cat)
    prod_ids = np.sort(rng.choice(np.arange(1_000_000, 60_000_000), size=N_PRODUCTS, replace=False))
    prod_cat = rng.integers(0, n_cat, size=N_PRODUCTS)
    cat_price = rng.uniform(15, 900, size=n_cat)
    prod_price = np.round(cat_price[prod_cat] * rng.lognormal(0, 0.45, size=N_PRODUCTS), 2)
    brands = [f"brand{i:03d}" for i in range(150)]
    prod_brand = np.array([brands[(c * 6 + rng.integers(0, 12)) % len(brands)] for c in prod_cat])
    code_missing = rng.random(N_PRODUCTS) < 0.30
    brand_missing = rng.random(N_PRODUCTS) < 0.12
    popularity = rng.pareto(1.2, size=N_PRODUCTS) + 1
    by_cat = {c: np.flatnonzero(prod_cat == c) for c in range(n_cat)}

    start = datetime(2019, 10, 1, tzinfo=timezone.utc)
    user_ids = rng.choice(np.arange(510_000_000, 570_000_000), size=N_USERS, replace=False)
    rows = []
    for uid in user_ids:
        favs = rng.choice(n_cat, size=rng.integers(1, 4), replace=False)
        n_sessions = max(1, int(rng.lognormal(0.7, 0.9)))
        for _ in range(n_sessions):
            cat = rng.choice(favs) if rng.random() < 0.8 else rng.integers(0, n_cat)
            pool = by_cat[cat]
            if len(pool) == 0:
                continue
            w = popularity[pool] / popularity[pool].sum()
            t = start + timedelta(seconds=float(rng.uniform(0, 31 * 86400 - 3600)))
            session = str(uuid.UUID(int=int(rng.integers(0, 2**63)) << 64 | int(rng.integers(0, 2**63))))
            for _ in range(1 + rng.poisson(3)):
                p = rng.choice(pool, p=w)
                events = ["view"] * (1 + rng.poisson(0.4))
                if rng.random() < 0.12:
                    events.append("cart")
                    if rng.random() < 0.02:
                        events.append("remove_from_cart")
                    elif rng.random() < 0.45:
                        events.append("purchase")
                for ev in events:
                    t += timedelta(seconds=float(rng.integers(5, 240)))
                    rows.append((
                        t, ev, int(prod_ids[p]), int(cat_ids[prod_cat[p]]),
                        "" if code_missing[p] else CATEGORY_CODES[prod_cat[p]],
                        "" if brand_missing[p] else prod_brand[p],
                        f"{prod_price[p]:.2f}", int(uid), session,
                    ))

    rows.sort(key=lambda r: r[0])
    out = Path(OUT_FILE)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["event_time", "event_type", "product_id", "category_id", "category_code",
                    "brand", "price", "user_id", "user_session"])
        for r in rows:
            w.writerow([r[0].strftime("%Y-%m-%d %H:%M:%S UTC"), *r[1:]])
    print(f"Wrote {len(rows):,} synthetic events for {N_USERS:,} users and {N_PRODUCTS:,} products to {out}")


if __name__ == "__main__":
    main()
