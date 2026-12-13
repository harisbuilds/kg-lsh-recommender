# KG-LSH Recommender

Next-product recommendation for e-commerce that combines **MinHash LSH** (find shoppers with a similar
history) with a **knowledge graph** in Neo4j (categories, complementary categories, brands, price bands).

The project includes:

- **REES46** (October 2019) and **Amazon Reviews 2023** experiments.
- An **Apache Spark** version of the LSH.
- A **web demo app** that recommends live and shows each step for a real shopper.
- **LLM enrichment**, which names the product categories that have no label in REES46.
- A reproduction of the baseline paper: Rocha-Junior et al., *On the performance of LSH-based Recommender Systems for E-commerce*, DKE 2026.

**Main result** (REES46, `paper` target, 3,000 test shoppers × 5 repetitions; see [How results are measured](#how-results-are-measured)):

| Method                          | AP@5   | Recall@10 | NDCG@10 |
|---------------------------------|--------|-----------|---------|
| Popularity                      | 3.55%  | 9.87%     | 8.66%   |
| LSH (paper)                     | 5.24%  | 14.25%    | 12.38%  |
| KG only                         | 9.53%  | 20.98%    | 19.54%  |
| **LSH + KG scoring (ours)**     | **10.80%** | **22.92%** | **21.51%** |

All tables are in [results/](results/).

---

## Project structure

```
kg-lsh-recommender/
├── config.py              # all settings and paths
├── app/                   # web demo: server.py, demo.py, static/ (HTML, CSS, JS)
├── data_prep/             # download, clean, build the KG, LLM enrichment
├── experiments/           # experiments and analyses
├── utils/                 # LSH, Spark LSH, KG scoring, Neo4j loading
├── tests/                 # pytest tests
├── dataset/               # data files (not in git, created by the scripts)
├── results/               # result tables (.md and .csv)
└── paper_reproduction/    # reproduction of the baseline paper (own README)
```

---

## Prerequisites

| Requirement | Needed for |
|---|---|
| Python 3.12 | everything |
| Java 17 or 21 | Spark experiments |
| Neo4j 5 ([Neo4j Desktop](https://neo4j.com/download/)) | loading and browsing the KG. **Optional:** without Neo4j, the experiments read the KG from the CSV files in `dataset/*/kg/`. |
| 8 GB RAM, ~20 GB free disk | the full REES46 October file (5.3 GB CSV) |
| Kaggle account | downloading REES46 |
| OpenAI-compatible API key | only to run the LLM labelling again (the labels are already in `dataset/enriched/labels.json`) |

The enriched and Amazon KGs go into their own Neo4j databases, named `enriched` and `amazon`.
Create these databases in Neo4j Desktop. Neo4j Community Edition supports only one database.

---

## Setup

```bash
git clone <repo-url> kg-lsh-recommender
cd kg-lsh-recommender

python3.12 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env              # then fill in NEO4J_PASSWORD (and LLM_API_KEY if needed)
```

`.env` is git-ignored. Never commit real keys.

### Get the data

**REES46:** download `2019-Oct.csv` from Kaggle
([eCommerce behavior data from multi category store](https://www.kaggle.com/datasets/mkechinov/ecommerce-behavior-data-from-multi-category-store))
and place it at `dataset/rees46/2019-Oct.csv`:

```bash
kaggle datasets download -d mkechinov/ecommerce-behavior-data-from-multi-category-store -f 2019-Oct.csv -p dataset/rees46
unzip dataset/rees46/2019-Oct.csv.zip -d dataset/rees46 && rm dataset/rees46/2019-Oct.csv.zip
```

**Amazon Reviews 2023:** downloaded by a script (see step 6 below).

---

## How to run

Run every command from the repository root.

### 1. Prepare REES46 and build the knowledge graph

```bash
python -m data_prep.prepare_rees46            # -> dataset/rees46/events_oct.parquet
python -m data_prep.build_kg                  # -> dataset/rees46/kg/*.csv and loads Neo4j
python -m data_prep.build_kg --no-neo4j       #    (same, without Neo4j)
```

### 2. Run the experiments

```bash
python -m experiments.run_experiments                 # all: signature, actions, main, timing
python -m experiments.run_experiments main            # only the main comparison
SAMPLE=0.05 python -m experiments.run_experiments main   # quick test on 5% of shoppers (~3 min)
```

### 3. Spark version

```bash
python -m experiments.run_spark_experiments           # signature, bands, actions, main, timing, scaling
python -m experiments.run_spark_experiments main
```

### 4. Further analyses (after step 2)

```bash
python -m experiments.cold_start         # new products that no shopper has seen yet
python -m experiments.explain_results    # where each method wins
python -m experiments.missed_products    # which hidden products all methods miss
```

### 5. LLM enrichment (products without a category name)

```bash
python -m data_prep.llm_product_table              # find products with no category_code
python -m data_prep.llm_describe_groups            # optional: describe each group for the LLM
python -m data_prep.llm_label test 50              # optional: accuracy test on 50 named groups (API key)
python -m data_prep.llm_label label                # optional: label all groups (API key) -> labels.json
python -m data_prep.llm_build_enriched             # -> dataset/enriched/events_oct_enriched.parquet

DATASET=enriched python -m data_prep.build_kg
DATASET=enriched python -m experiments.run_experiments main

python -m experiments.same_exam export             # same test shoppers before vs. after enrichment
DATASET=enriched python -m experiments.same_exam run
```

The `labels.json` in the repo is the one used in the results, so the LLM calls can be skipped.

### 6. Amazon Reviews 2023

```bash
python -m data_prep.download_amazon                # 4 categories, 5-core ratings + metadata
python -m data_prep.prepare_amazon                 # -> dataset/amazon/ and the "amazon" Neo4j database (--no-neo4j to skip)
DATASET=amazon python -m experiments.run_experiments
DATASET=amazon python -m experiments.run_spark_experiments main
```

### 7. Demo app

```bash
python -m app.server                   # opens http://127.0.0.1:8000
SAMPLE=0.1 python -m app.server        # faster start on 10% of the shoppers
```

It needs the data from step 1 and the result tables in `results/`.

On the full data, the app builds the LSH index once (about a minute, shown on screen). After that, each
recommendation takes a few milliseconds. The app has four pages:

| Page | Shows |
|---|---|
| How it works | the pipeline, the two signals (LSH and KG) and how the test works |
| Live demo | a real test shopper, step by step: history and hidden products, look-alike shoppers with their MinHash signatures, the KG profile, and the four methods side by side with hits marked. Use `β` to change the KG weight and `N` for the next shopper |
| Build a shopper | search products, add views, carts and buys, and get recommendations at once |
| Results | the result tables as charts: all datasets and targets, speed, Spark scaling, cold start |

Click any product to see why it was recommended. Use `PORT=8080` for another port.

### 8. Paper reproduction

See [paper_reproduction/README.md](paper_reproduction/README.md).

### Run options

Run options are environment variables. All other settings are in [config.py](config.py).

| Variable | Default | Meaning |
|---|---|---|
| `DATASET` | `rees46` | `rees46`, `enriched` or `amazon` |
| `SAMPLE` | `1` | fraction of shoppers to keep, for quick tests |
| `BETA` | `3` (Amazon `1`) | weight of the KG score in *LSH + KG scoring* |
| `PARENT_CREDIT` | empty | e.g. `0.5,0.25`: partial KG credit for the parent and grandparent category |
| `SPARK_DRIVER_MEMORY` | `3g` | Spark driver memory |
| `SPARK_PARTITIONS` | `64` | Spark partitions |

On Windows PowerShell, set a variable with `$env:DATASET="amazon"` before the command.

---

## How results are measured

**Test setup.**

- Shoppers with 10–99 products are split into training shoppers and 5% test shoppers.
- Each test shopper's top products are hidden. The method must recommend them from the rest of the shopper's history.
- Results are averaged over 5 random splits.
- β is chosen on a separate validation split.

**Three test targets:**

| Target | Hidden products |
|---|---|
| `paper` | the 5 products the shopper interacted with most (as in the paper) |
| `intent` | 5 products the shopper added to the cart or bought |
| `light` | 1 product of a shopper with only 3–9 products |

**Metrics** (list of 20 recommendations):

| Metric | What it tells |
|---|---|
| AP@5, P@5 | precision of the top 5, with and without rank order |
| Recall@5/10/20 | share of hidden products found in the top k |
| NDCG@5/10/20 | like recall, but hits higher in the list count more |
| coverage | share of the catalog that is ever recommended |
| long_tail | share of recommendations outside the 10% most popular products |
| scoring_ms | time per shopper for lookup, scoring and ranking |

**Output.** Each run writes a `.md` table and a `.csv` file to `results/<dataset>/`.
Spark runs write to `results/<dataset>_spark/`. `SAMPLE` and `PARENT_CREDIT` runs get a suffix, e.g. `results/rees46_sample5/`.

| File | Content |
|---|---|
| `main_results.md` | all methods on all targets (the main table) |
| `main_per_rep.csv` | every repetition, for standard deviations |
| `signature_study.md` | quality vs. MinHash signature length |
| `actions_study.md` | ways of weighting view / cart / purchase |
| `timing_study.md` | build time, lookup time, memory |
| `bands_study.md`, `scaling_study.md` | Spark LSH banding and core scaling |
| `cold_start_top10/` | recommending new products |
| `examples.md` | example recommendations for real shoppers |

### Tests

```bash
python -m pytest -q tests
```

The tests check three things:

- The LSH gives the same result as the paper reproduction.
- The Spark LSH finds the same neighbours.
- The Amazon pipeline is correct.

They need no downloaded data.

---

## License

[Apache 2.0](LICENSE)
