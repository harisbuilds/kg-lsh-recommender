# Reproducing the LSH-based recommender on REES46

This code re-implements the system and the experiments of:

> Rocha-Junior, J. B., de Andrade, D. C., Neri, P. O. S., Duarte, A. A. (2026).
> *On the performance of LSH-based Recommender Systems for E-commerce.*
> Data & Knowledge Engineering 164, 102610. doi:10.1016/j.datak.2026.102610

The paper used private data from a Brazilian shop (Sanar). Here the same method runs on the public
**REES46** event logs, which have the same three actions (view, cart, purchase).

This is the **baseline** for our project. The KG and LLM parts will be added on top of it later, so
this step only aims to reproduce the paper faithfully.

---

## 1. Get the data

Kaggle dataset **"eCommerce behavior data from multi category store"** (REES46):

```bash
pip install kaggle          # needs your Kaggle API token in ~/.kaggle/kaggle.json
kaggle datasets download -d mkechinov/ecommerce-behavior-data-from-multi-category-store -p data/raw --unzip
```

You get `2019-Oct.csv` (about 42M events, ~5 GB) and `2019-Nov.csv` (about 67M events, ~9 GB).
**Start with October only.** It is more than enough for the reproduction.

Each row is one event, with the columns
`event_time, event_type, product_id, category_id, category_code, brand, price, user_id, user_session`.

## 2. Install and test

```bash
pip install -r requirements.txt
python -m pytest -q          # 10 small checks, including the paper's Fig. 2 example
```

Both scripts have **no command-line options**. Each one has a `Settings` block of plain variables at the
top: edit those, then run the script with `python <script>.py`. Paths are relative to the script's folder,
so it can be run from anywhere.

## 3. Prepare the data (once per file)

In `prepare_rees46.py`, set `INPUT_FILES` and `OUT_DIR` (by default
`../../dataset/multi-category-behavioral-events.csv`, the October and November files merged, and
`data/processed/rees46`), then:

```bash
python prepare_rees46.py
```

This reads the CSV in chunks of 1M rows, so it never loads a whole multi-GB file, and saves two small tables:

| File | One row per | Columns |
|---|---|---|
| `interactions.parquet` | user, product, action | `user_id, product_id, event (0=view, 1=cart, 2=purchase), count` |
| `products.parquet` | product | `category_id, category_code, brand, price, first_seen, last_seen, n_events` |
| `prep_report.json` | run | rows read/kept/dropped, share of products with no category or brand |

The products table is not needed for the paper. It is saved now because our KG step needs category,
brand, price and first-seen date, and the missing-category share is exactly the gap the LLM will fill.

On the merged file (110M rows, 14.7 GB) this took 11.4 minutes and peaked at 9.5 GB of memory (on an
8 GB machine, so part of it was swapped). If memory is tight, set `CHUNKSIZE = 300_000`. To combine months, list the files oldest first
(`INPUT_FILES = [HERE / "data/raw/2019-Oct.csv", HERE / "data/raw/2019-Nov.csv"]`); the order only
affects the "latest price" column.

## 4. Run the paper's experiments

In `run_paper_experiments.py`, set `DATA_DIR` (the `OUT_DIR` of step 3) and `OUT_DIR`, then:

```bash
python run_paper_experiments.py
```

* `QUICK = False` (the default) runs the full protocol (200 repetitions, as in the paper; about 13 minutes).
  `QUICK = True` runs 10 repetitions with at most 100 test users each, in under a minute; give it a different `OUT_DIR`.
* The default settings build the **paper-like REES46 subset** described in section 5 below.
* `CHECK_NEIGHBOURS = True` also measures how many of the exact Jaccard neighbours the LSH Forest finds.

**Larger settings (for later).** Set `TOP_PRODUCTS = None`, or raise `SAMPLE_USERS` on a larger file, to see
what happens when the catalog and user base grow. The paper warns about this itself (Section 5.1: "a larger
number of products would require more users"). Those runs will motivate our scalability work.

### Output files (in `OUT_DIR`)

| File | What it holds |
|---|---|
| `summary.md` | Main table: index size, build time, query time (split into MinHash / lookup / scoring), recall, P@5, AP@5 for every setting, plus a popularity reference |
| `summary.csv` | Same numbers, with mean and standard deviation over repetitions |
| `per_rep.csv` | One row per repetition and setting (for your own plots or significance tests) |
| `fig4_index_size.png` … `fig8_average_precision.png` | The paper's Figs. 4-8 layout: (a) varying signature length at 450 users, (b) varying indexed users at signature 150 |
| `dataset_stats.json` | Users, items and average actions per user, next to the paper's numbers |
| `neighbour_quality.json` | (with `CHECK_NEIGHBOURS = True`) share of the exact Jaccard top-10 neighbours that LSH finds |
| `config.json` | Every setting used, so a run can be repeated exactly |

## 5. Paper-like REES46 baseline: settings and why

**Goal.** Cut REES46 down to a subset that looks like the paper's dataset, run the paper's protocol on it, and
check that our implementation behaves like the paper's method.

**What the paper's dataset looks like (Section 4.5):** 4,694 users and 1,041 items, all users with at least 10 and
fewer than 100 distinct items, and on average 16.5 VISITED, 3.8 CART_ADDED and 1.0 BOUGHT actions per user.
Without extra settings, REES46 users browse far more and cart far less (42.7 / 2.1 / 0.85 on the same catalog and
user filter), so the settings below also select users by their action mix.

### Settings

| Setting | Value | Why |
|---|---|---|
| `INPUT_FILES` (prepare) | merged Oct + Nov 2019 file | Use all the REES46 data we have, so enough paper-like users are left after filtering |
| `TOP_PRODUCTS` | 1272 | The paper's shop sold 1,272 products; keep the 1,272 products with the most distinct users |
| `MIN_ITEMS`, `MAX_ITEMS` | 10, 100 | The paper's user filter: at least 10 and fewer than 100 distinct items |
| `MIN_CARTS`, `MAX_VIEWS` | 2, 20 | **Not in the paper.** Keeps users with at least 2 carts and at most 20 views, so the actions per user match the paper's (see below) |
| `SAMPLE_USERS` | 4694 | The paper's number of users |
| `CATEGORY_PREFIX` | `None`; also run with `"electronics.smartphone"` | The paper's data comes from one specialised shop. The smartphone category is the closest REES46 match: 1,001 items after filtering, against the paper's 1,041 |
| Protocol | unchanged | 200 repetitions, 95% / 5% split, 5 hidden items, signature 50–250, indexed users 150–750, defaults 150 and 450, as in the paper |

**How `MIN_CARTS` and `MAX_VIEWS` were chosen.** We tried every combination of 1–4 carts with 15, 18, 20, 22,
25, 30 or no view cap, on the 1,272-product catalog after the 10–99 items filter. We kept the one closest to the
paper's 16.5 / 3.8 / 1.0 that still leaves at least three times the 4,694 users needed (15,614 users pass). We
first tried reweighting users to hit the paper's averages instead. It matched them only through a few extreme
users, and a real sample of 4,694 users then had 0.8 carts per user, so we dropped it.

**Why only the smartphone category.** Inside one category the filters leave far fewer users. Only
`electronics` (10,359 users) and `electronics.smartphone` (7,766) have more than the 4,694 needed; every other
category has fewer than 2,000.

**Comparison point.** The same settings with `MIN_CARTS = None` and `MAX_VIEWS = None` give the *natural* REES46
subset: same catalog and item filter, random users.

### Resulting datasets

| | Paper | Paper-like | Paper-like, smartphones | Natural |
|---|---|---|---|---|
| Users | 4,694 | 4,694 | 4,694 | 4,694 |
| Items | 1,041 | 1,272 | 1,001 | 1,269 |
| VISITED per user | 16.5 | 17.3 | 17.3 | 42.7 |
| CART_ADDED per user | 3.8 | 3.6 | 3.6 | 2.1 |
| BOUGHT per user | 1.0 | 1.2 | 1.2 | 0.85 |
| Results folder | | `results/rees46_paper_like` | `results/rees46_paper_like_electronics_smartphone` | `results/rees46_natural` |

### Is our method close to the paper's?

All runs use the full protocol (200 repetitions). "a → b" means from 150 to 750 indexed users at signature 150.

| | Paper | Paper-like | Paper-like, smartphones |
|---|---|---|---|
| Index size grows linearly with users and signature | yes | yes | yes |
| Index size, a → b | 0.4 → 2.2 MB | 0.20 → 1.01 MB | 0.20 → 1.01 MB |
| Build time, a → b | 0.4 → 1.7 s | 0.08 → 0.39 s | 0.08 → 0.38 s |
| Query time (default setting) | about 0.4 s | 0.86 ms | 0.85 ms |
| Recall (index), a → b | about 80% → 95% | 83% → 98% | 91% → 98% |
| Recall flat across signature length | yes | yes | yes |
| AP@5, default setting | 13–15% | 4.1% | 6.5% |
| AP@5, signature 50 → 250 | 13% → 15% → below 13% | 4.1 → 3.9% (flat) | 6.6 → 6.3% (flat) |
| Popularity AP@5 | not reported | 8.0% | 10.7% |

* **Close to the paper:** how index size, build time and recall change with signature length and indexed
  users. Recall (index) follows the paper's curve. This supports that the implementation follows the paper's
  method.
* **Not close to the paper:** AP@5. It stays well below the paper even with paper-like users and a single-category
  catalog, and a popularity baseline is higher in every run. Query time is about 500 times lower than the paper's,
  most likely because the paper's measurement included notebook and pandas overhead.

---

## How the code follows the paper

| Paper | Code | Notes |
|---|---|---|
| Relationships visited / cart-added / bought (Sec. 3) | `data.EVENT_CODES` | REES46 `view`, `cart`, `purchase`; other event types (e.g. `remove_from_cart`) are dropped and counted |
| Alg. 2 `build_minhash`: prefix + item tokens | `recommender.UserProfile.tokens`, `build_minhash` | Tokens `V:<id>`, `C:<id>`, `B:<id>`; a set, so repeats add nothing to the MinHash |
| Alg. 1 `build_index`: add relevant users until `m` | `LSHRecommender.build_index` | datasketch `MinHashLSHForest`, as in the paper |
| Alg. 3 `recommended_items`: query `2k` neighbours, weights V=1, C=4, B=8, top-k by min-heap | `LSHRecommender.recommend` | Every action counts in the score (5 visits = 5), as in the paper's example |
| Users with ≥10 and <100 distinct items (Sec. 4.5) | `data.filter_users` | |
| 200 repetitions, 95% / 5% user split, indexed users drawn at random from train (Sec. 4.5) | `experiment.run_experiment` | |
| Hide the 5 most common items of each test user, predict them from the rest (Sec. 4.5) | `evaluation.hold_out_most_common` | |
| Recall, P@k, AveragePrecision@n (Eqs. 1-3) | `evaluation` | AP@n divides by n, exactly as Eq. 3 |
| Signature 50-250, indexed users 150-750, defaults 150 and 450 (Table 2) | `experiment.ExperimentConfig` | |
| Index size, build time, query time (Sec. 4.4) | `experiment._evaluate_lsh` | |

### Where the paper is not specific, and what this code does

1. **Which "recall".** The paper says recall "takes all retrieved items into account", grows with the number
   of indexed users, and hardly changes with signature length. Two readings are reported:
   * `recall_candidates`: hidden items that appear anywhere in the 2k neighbours' histories;
   * `recall_index`: hidden items that appear in any indexed user's history.

   The paper's pattern (80% → 95% as users grow, flat in signature length) fits `recall_index` best.
   Report both, and say which one you compare with.
2. **k = 5.** The paper hides 5 items and says it predicts "the five items missing", so lists of 5 and AP@5 are used.
3. **Forest size.** The number of prefix trees (datasketch `l`) is not given; datasketch's default of 8 is used (`FOREST_TREES`).
4. **MinHash version.** datasketch 2.x makes you choose a hashing scheme. `legacy` is used because it is what
   older versions (the ones the paper used) applied by default. All users share seed 1.
5. **Ties.** When two items have the same number of actions (hold-out) or the same score (ranking), the
   smaller product id wins, so every run gives the same result.
6. **"Most common items"** means the items with the most actions (views + carts + purchases, counting repeats).
7. **Index size** is the size of the pickled LSH Forest. The paper does not say how it measured size.
8. **Query time** is the wall time of one call to `recommend()`, including building the user's MinHash, as
   Algorithm 3 does. It is also split into MinHash / lookup / scoring.
9. **Same splits for every setting.** In repetition r, every setting uses the same train/test split, and
   the 150 indexed users are the first 150 of the 450. Differences between settings are then not caused
   by different random splits.
10. **Catalog subset** (`TOP_PRODUCTS`, `CATEGORY_PREFIX`) is not in the paper. It is added so REES46
    can be cut down to the paper's shop size.
11. **Behaviour filter** (`MIN_CARTS`, `MAX_VIEWS`, in `data.filter_behaviour`) is not in the paper. It is added
    so REES46 users have the paper's mix of actions (section 5).

### Extras that are not in the paper (clearly separate)

* **Popularity reference:** recommends the most popular unseen items. AP@5 means little without a simple
  point of comparison, and the paper had none.
* **Neighbour check** (`CHECK_NEIGHBOURS`): how many of the exact top-10 Jaccard neighbours the LSH Forest
  returns. This shows how approximate the index is.

---

## What to expect when comparing with the paper

Compare **shapes and orders of magnitude**, not exact numbers; the shops are different. The paper reports:

| Measure | Paper |
|---|---|
| Index size | 0.9 → 1.7 MB (signature 50 → 250); 0.4 → 2.2 MB (150 → 750 users) |
| Build time | 0.8 → 1.6 s; 0.4 → 1.7 s |
| Query time | 0.07 → 0.37 s, about 0.4 s at 750 users |
| Recall | about 80% → 95% as users go 150 → 750 |
| AP@5 | 13% (sig 50) → 15% (sig 200) → below 13% (sig 250); below 13% → 14% (150 → 750 users) |

Expect **much lower query times** than 0.4 s. The breakdown shows the LSH lookup itself takes well under a
millisecond here. The paper's 0.4 s most likely includes notebook and pandas overhead. This is evidence for
our defence: the cost is not in LSH.

### Test run on synthetic data (a code check only, not a result)

`make_synthetic_rees46.py` writes a fake file in the REES46 format (519k events, 30k shoppers, 3k products).
The full protocol on it (200 repetitions × 9 settings × 235 test users) took **25 minutes** on one CPU core;
`QUICK = True` takes about 1 minute. Real October data should take a similar time, because after `TOP_PRODUCTS`
and `SAMPLE_USERS` the experiment has the same size.

| Signature | Indexed users | Index MB | Build s | Query ms (MinHash / lookup / scoring) | Recall (2k neighbours) | Recall (index) | P@5 | AP@5 |
|---|---|---|---|---|---|---|---|---|
| 50 | 450 | 0.26 | 0.206 | 0.76 (0.47 / 0.21 / 0.07) | 55.8% | 98.9% | 15.4% | 11.4% |
| 150 | 150 | 0.20 | 0.146 | 1.49 (0.95 / 0.47 / 0.06) | 45.2% | 89.8% | 12.5% | 8.7% |
| 150 | 450 | 0.60 | 0.439 | 1.64 (0.98 / 0.58 / 0.08) | 55.6% | 98.9% | 15.5% | 11.5% |
| 150 | 750 | 1.01 | 0.724 | 1.67 (0.97 / 0.61 / 0.08) | 57.0% | 99.8% | 16.2% | 12.1% |
| 250 | 450 | 0.98 | 0.668 | 2.53 (1.47 / 0.97 / 0.08) | 55.6% | 98.9% | 15.5% | 11.4% |
| popularity | - | - | - | - | - | - | 7.5% | 3.8% |

The code behaves the way the paper describes:
* index size grows in a straight line with both signature length and indexed users;
* recall rises with indexed users and stays flat across signature lengths.

Two things to watch on the real data:
* **The lookup is under 1 ms.** About 60% of the query time is building the user's MinHash.
* **The forest found only 31% of the exact top-10 neighbours.** The true neighbours had a Jaccard
  similarity of only about 0.10, and at such low overlap the LSH Forest is very approximate.

---

## Files

```
rees_lsh_repro/
├── prepare_rees46.py          step 1: raw CSV -> interactions + products tables
├── run_paper_experiments.py   step 2: the paper's protocol, tables and figures
├── freeze_subset.py           step 3: save one subset (default: paper-like smartphones) for the KG / LLM work
├── make_synthetic_rees46.py   fake REES46-format file, only for testing the code
├── lshrec/
│   ├── data.py                reading, cleaning, catalog selection, user filter
│   ├── recommender.py         Algorithms 1-3 (+ popularity reference, neighbour check)
│   ├── evaluation.py          hold-out and metrics (Eqs. 1-3)
│   ├── experiment.py          repetitions, sweeps, summaries
│   └── plots.py               Figs. 4-8 style plots
├── tests/test_core.py
└── requirements.txt
```
