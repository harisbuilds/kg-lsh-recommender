from __future__ import annotations

import logging
import time
from pathlib import Path

import numpy as np

from lshrec.data import (
    PAPER_DATASET_STATS,
    dataset_stats,
    filter_behaviour,
    filter_users,
    load_table,
    sample_users,
    save_json,
    select_catalog,
)
from lshrec.experiment import (
    PAPER_REPORTED,
    ExperimentConfig,
    config_to_dict,
    run_experiment,
    summarise,
)
from lshrec.plots import make_figures
from lshrec.recommender import LSHRecommender, build_profiles, summarise_neighbour_quality
from lshrec.evaluation import hold_out_most_common

HERE = Path(__file__).resolve().parent

DATA_DIR = HERE / "data/processed/rees46"
OUT_DIR = HERE / "results/rees46_paper_like"

TOP_PRODUCTS = 1272
CATEGORY_PREFIX = None
MIN_ITEMS = 10
MAX_ITEMS = 100
MIN_CARTS = 2
MAX_VIEWS = 20
SAMPLE_USERS = 4694
SAMPLE_SEED = 0

QUICK = False
REPS = 200
K = 5
TEST_FRACTION = 0.05
MAX_TEST_USERS = None
SIG_LENGTHS = (50, 100, 150, 200, 250)
INDEXED_USERS = (150, 300, 450, 600, 750)
DEFAULT_SIG = 150
DEFAULT_M = 450
FOREST_TREES = 8
SEED = 42
WITH_POPULARITY = True
CHECK_NEIGHBOURS = True
LOG_LEVEL = "INFO"


def _write_markdown(summary, path: Path, k: int) -> None:
    lines = [
        f"| Signature | Indexed users | Index MB | Build s | Query ms (MinHash / lookup / scoring) "
        f"| Recall (2k neighbours) | Recall (index) | P@{k} | AP@{k} |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for _, r in summary[summary["method"] == "lsh"].iterrows():
        lines.append(
            f"| {int(r.signature_length)} | {int(r.indexed_users)} | {r.index_size_mb_mean:.2f} | "
            f"{r.build_time_s_mean:.3f} | {r.query_time_ms_mean:.2f} ({r.query_minhash_ms_mean:.2f} / "
            f"{r.query_lookup_ms_mean:.2f} / {r.query_scoring_ms_mean:.2f}) | {r.recall_candidates_mean:.1%} | "
            f"{r.recall_index_mean:.1%} | {r.precision_at_k_mean:.1%} | {r.ap_at_k_mean:.1%} |"
        )
    pop = summary[summary["method"] == "popularity"]
    if not pop.empty:
        r = pop.iloc[0]
        lines.append(f"| popularity | - | - | - | - | - | - | {r.precision_at_k_mean:.1%} | {r.ap_at_k_mean:.1%} |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    logging.basicConfig(level=LOG_LEVEL, format="%(asctime)s %(levelname)s %(message)s")
    log = logging.getLogger("run")

    reps, max_test_users = REPS, MAX_TEST_USERS
    if QUICK:
        reps = min(reps, 10)
        max_test_users = max_test_users or 100
    if MIN_ITEMS <= 5:
        raise ValueError("MIN_ITEMS must be > 5, because 5 items are hidden from each test user.")

    out = Path(OUT_DIR)
    out.mkdir(parents=True, exist_ok=True)

    interactions = load_table(DATA_DIR, "interactions")
    products = load_table(DATA_DIR, "products") if CATEGORY_PREFIX else None
    log.info("Loaded %s interaction rows", f"{len(interactions):,}")
    subset = select_catalog(interactions, products, TOP_PRODUCTS, CATEGORY_PREFIX)
    subset = filter_users(subset, MIN_ITEMS, MAX_ITEMS)
    subset = filter_behaviour(subset, MIN_CARTS, MAX_VIEWS)
    log.info("%s users pass the item and behaviour filters", f"{subset['user_id'].nunique():,}")
    subset = sample_users(subset, SAMPLE_USERS, SAMPLE_SEED)
    stats = dataset_stats(subset)
    save_json({"ours": stats, "paper": PAPER_DATASET_STATS}, out / "dataset_stats.json")
    log.info("Subset: %s users, %s items, avg actions per user %s (paper: 4,694 users, 1,041 items, "
             "V 16.5 / C 3.8 / B 1.0)", f"{stats['users']:,}", f"{stats['items']:,}", stats["avg_actions_per_user"])

    if stats["users"] > 200_000:
        log.warning("%s users after filtering: building their profiles needs several GB of RAM and every "
                    "repetition will have %s test users. Consider SAMPLE_USERS and/or MAX_TEST_USERS.",
                    f"{stats['users']:,}", f"{int(stats['users'] * TEST_FRACTION):,}")
    profiles = build_profiles(subset)

    cfg = ExperimentConfig(
        signature_lengths=SIG_LENGTHS,
        indexed_users=INDEXED_USERS,
        default_signature_length=DEFAULT_SIG,
        default_indexed_users=DEFAULT_M,
        repetitions=reps,
        k=K,
        test_fraction=TEST_FRACTION,
        max_test_users=max_test_users,
        forest_trees=FOREST_TREES,
        split_seed=SEED,
        with_popularity=WITH_POPULARITY,
    )
    settings_used = {
        "data_dir": str(DATA_DIR), "out_dir": str(OUT_DIR), "top_products": TOP_PRODUCTS,
        "category_prefix": CATEGORY_PREFIX, "min_items": MIN_ITEMS, "max_items": MAX_ITEMS,
        "min_carts": MIN_CARTS, "max_views": MAX_VIEWS,
        "sample_users": SAMPLE_USERS, "sample_seed": SAMPLE_SEED, "quick": QUICK,
        "check_neighbours": CHECK_NEIGHBOURS,
    }
    save_json({**config_to_dict(cfg), "script_settings": settings_used}, out / "config.json")
    log.info("Running %d settings x %d repetitions", len(cfg.settings), cfg.repetitions)
    t0 = time.perf_counter()
    per_rep = run_experiment(profiles, cfg)
    log.info("Experiment finished in %.1f s", time.perf_counter() - t0)

    per_rep.to_csv(out / "per_rep.csv", index=False)
    summary = summarise(per_rep)
    summary.to_csv(out / "summary.csv", index=False)
    _write_markdown(summary, out / "summary.md", cfg.k)
    figs = make_figures(summary, cfg.default_signature_length, cfg.default_indexed_users, out)

    if CHECK_NEIGHBOURS:
        rng = np.random.default_rng(cfg.split_seed)
        users = np.array(sorted(profiles))
        perm = rng.permutation(users)
        n_test = max(1, int(round(cfg.test_fraction * len(users))))
        train, test = perm[n_test:], perm[:n_test]
        rec = LSHRecommender(cfg.default_signature_length, cfg.forest_trees)
        rec.build_index(train, profiles, cfg.default_indexed_users)
        q = [summarise_neighbour_quality(rec, hold_out_most_common(profiles[u]).query, 2 * cfg.k)
             for u in test[: (cfg.max_test_users or len(test))]]
        nq = {"neighbour_recall_vs_exact": float(np.mean([x["neighbour_recall"] for x in q])),
              "mean_exact_jaccard_of_true_neighbours": float(np.mean([x["mean_exact_jaccard"] for x in q]))}
        save_json(nq, out / "neighbour_quality.json")
        log.info("LSH found %.1f%% of the exact top-%d Jaccard neighbours", 100 * nq["neighbour_recall_vs_exact"], 2 * cfg.k)

    d = summary[(summary["method"] == "lsh")
                & (summary["signature_length"] == cfg.default_signature_length)
                & (summary["indexed_users"] == cfg.default_indexed_users)]
    if not d.empty:
        r = d.iloc[0]
        log.info("Default setting (signature %d, %d indexed users): recall %.1f%% (2k neighbours) / %.1f%% (index), "
                 "AP@%d %.1f%%, query %.2f ms, index %.2f MB, build %.3f s",
                 cfg.default_signature_length, cfg.default_indexed_users,
                 100 * r.recall_candidates_mean, 100 * r.recall_index_mean, cfg.k, 100 * r.ap_at_k_mean,
                 r.query_time_ms_mean, r.index_size_mb_mean, r.build_time_s_mean)
    log.info("Paper reports: %s", PAPER_REPORTED)
    log.info("Wrote %s, summary.md and %d figures to %s", "per_rep.csv / summary.csv", len(figs), out)


if __name__ == "__main__":
    main()
