from __future__ import annotations

import logging
import time
from dataclasses import asdict, dataclass, field
from typing import Mapping

import numpy as np
import pandas as pd

from .evaluation import (
    HoldOut,
    average_precision_at_n,
    hold_out_most_common,
    precision_at_k,
    recall_of,
)
from .recommender import LSHRecommender, PopularityRecommender, UserProfile

log = logging.getLogger(__name__)

PAPER_SIGNATURE_LENGTHS = (50, 100, 150, 200, 250)
PAPER_INDEXED_USERS = (150, 300, 450, 600, 750)


@dataclass
class ExperimentConfig:
    signature_lengths: tuple[int, ...] = PAPER_SIGNATURE_LENGTHS
    indexed_users: tuple[int, ...] = PAPER_INDEXED_USERS
    default_signature_length: int = 150
    default_indexed_users: int = 450
    repetitions: int = 200
    k: int = 5
    n_hidden: int = 5
    test_fraction: float = 0.05
    max_test_users: int | None = None
    forest_trees: int = 8
    neighbour_factor: int = 2
    minhash_seed: int = 1
    split_seed: int = 42
    with_popularity: bool = True
    settings: list[tuple[int, int]] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not 0 < self.test_fraction < 1:
            raise ValueError("test_fraction must be between 0 and 1.")
        if self.repetitions < 1:
            raise ValueError("repetitions must be >= 1.")
        if not self.settings:
            grid: list[tuple[int, int]] = []
            for sig in self.signature_lengths:
                grid.append((sig, self.default_indexed_users))
            for m in self.indexed_users:
                grid.append((self.default_signature_length, m))
            self.settings = list(dict.fromkeys(grid))


def _split(users: np.ndarray, test_fraction: float, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    perm = rng.permutation(users)
    n_test = max(1, int(round(test_fraction * len(users))))
    if n_test >= len(users):
        raise ValueError("Not enough users for a train/test split.")
    return perm[n_test:], perm[:n_test]


def _evaluate_lsh(
    rec: LSHRecommender,
    holdouts: list[HoldOut],
    k: int,
) -> dict[str, float]:
    indexed_items = rec.indexed_items()
    ap, p_at_k, r_at_k, r_cand, r_index, times, n_nb, n_cand, empty = ([] for _ in range(9))
    parts: dict[str, list[float]] = {"minhash": [], "lookup": [], "scoring": []}
    for h in holdouts:
        t0 = time.perf_counter()
        out = rec.recommend(h.query, k)
        times.append(time.perf_counter() - t0)
        for name in parts:
            parts[name].append(out.timings.get(name, 0.0))
        ap.append(average_precision_at_n(out.items, h.hidden, k))
        p_at_k.append(precision_at_k(out.items, h.hidden, k))
        r_at_k.append(recall_of(out.items, h.hidden))
        r_cand.append(recall_of(out.candidates.keys(), h.hidden))
        r_index.append(recall_of(indexed_items, h.hidden))
        n_nb.append(len(out.neighbours))
        n_cand.append(len(out.candidates))
        empty.append(len(out.items) == 0)
    times_ms = np.array(times) * 1000.0
    return {
        "ap_at_k": float(np.mean(ap)),
        "precision_at_k": float(np.mean(p_at_k)),
        "recall_at_k": float(np.mean(r_at_k)),
        "recall_candidates": float(np.mean(r_cand)),
        "recall_index": float(np.mean(r_index)),
        "query_time_ms": float(times_ms.mean()),
        "query_time_ms_p95": float(np.percentile(times_ms, 95)),
        "query_minhash_ms": float(np.mean(parts["minhash"]) * 1000.0),
        "query_lookup_ms": float(np.mean(parts["lookup"]) * 1000.0),
        "query_scoring_ms": float(np.mean(parts["scoring"]) * 1000.0),
        "neighbours_mean": float(np.mean(n_nb)),
        "candidates_mean": float(np.mean(n_cand)),
        "empty_rate": float(np.mean(empty)),
    }


def _evaluate_popularity(pop: PopularityRecommender, holdouts: list[HoldOut], k: int) -> dict[str, float]:
    ap, p_at_k, r_at_k = [], [], []
    for h in holdouts:
        items = pop.recommend(h.query, k)
        ap.append(average_precision_at_n(items, h.hidden, k))
        p_at_k.append(precision_at_k(items, h.hidden, k))
        r_at_k.append(recall_of(items, h.hidden))
    return {
        "ap_at_k": float(np.mean(ap)),
        "precision_at_k": float(np.mean(p_at_k)),
        "recall_at_k": float(np.mean(r_at_k)),
    }


def run_experiment(profiles: Mapping[int, UserProfile], cfg: ExperimentConfig) -> pd.DataFrame:
    users = np.array(sorted(profiles))
    if len(users) < 20:
        raise ValueError(f"Only {len(users)} users after filtering; need more for a 95/5 split.")
    max_m = max(m for _, m in cfg.settings)

    holdout_cache: dict[int, HoldOut] = {}
    rows: list[dict] = []
    t_start = time.perf_counter()

    for rep in range(cfg.repetitions):
        rng = np.random.default_rng(cfg.split_seed + rep)
        train, test = _split(users, cfg.test_fraction, rng)
        if cfg.max_test_users is not None:
            test = test[: cfg.max_test_users]
        if len(train) < max_m and rep == 0:
            log.warning("Only %d train users; settings with m > %d will index all of them.", len(train), len(train))

        holdouts = []
        for uid in test:
            if uid not in holdout_cache:
                holdout_cache[uid] = hold_out_most_common(profiles[uid], cfg.n_hidden)
            holdouts.append(holdout_cache[uid])

        if cfg.with_popularity:
            pop = PopularityRecommender(profiles, train)
            rows.append({"rep": rep, "method": "popularity", "signature_length": np.nan,
                         "indexed_users": np.nan, "n_test": len(holdouts),
                         **_evaluate_popularity(pop, holdouts, cfg.k)})

        for sig, m in cfg.settings:
            rec = LSHRecommender(sig, cfg.forest_trees, cfg.minhash_seed, cfg.neighbour_factor)
            build_s = rec.build_index(train, profiles, m)
            metrics = _evaluate_lsh(rec, holdouts, cfg.k)
            rows.append({
                "rep": rep, "method": "lsh", "signature_length": sig, "indexed_users": m,
                "indexed_actual": len(rec.indexed), "n_test": len(holdouts),
                "index_size_mb": rec.index_size_bytes() / 1e6,
                "build_time_s": build_s,
                **metrics,
            })

        if rep == 0 or (rep + 1) % max(1, cfg.repetitions // 10) == 0:
            elapsed = time.perf_counter() - t_start
            log.info("repetition %d/%d done (%.1f s elapsed)", rep + 1, cfg.repetitions, elapsed)

    return pd.DataFrame(rows)


METRICS = [
    "index_size_mb", "build_time_s", "query_time_ms", "query_time_ms_p95",
    "query_minhash_ms", "query_lookup_ms", "query_scoring_ms",
    "recall_candidates", "recall_index", "recall_at_k", "precision_at_k", "ap_at_k",
    "neighbours_mean", "candidates_mean", "empty_rate",
]


def summarise(per_rep: pd.DataFrame) -> pd.DataFrame:
    lsh = per_rep[per_rep["method"] == "lsh"]
    cols = [c for c in METRICS if c in lsh.columns]
    g = lsh.groupby(["signature_length", "indexed_users"])[cols]
    summary = g.mean().add_suffix("_mean").join(g.std().add_suffix("_std")).reset_index()
    summary.insert(0, "method", "lsh")

    pop = per_rep[per_rep["method"] == "popularity"]
    if not pop.empty:
        pcols = ["ap_at_k", "precision_at_k", "recall_at_k"]
        prow = {"method": "popularity"}
        for c in pcols:
            prow[f"{c}_mean"] = pop[c].mean()
            prow[f"{c}_std"] = pop[c].std()
        summary = pd.concat([summary, pd.DataFrame([prow])], ignore_index=True)
    return summary


PAPER_REPORTED = {
    "index_size_mb": {"sig 50 -> 250 (m=450)": "0.9 -> 1.7", "m 150 -> 750 (sig=150)": "0.4 -> 2.2"},
    "build_time_s": {"sig 50 -> 250 (m=450)": "0.8 -> 1.6", "m 150 -> 750 (sig=150)": "0.4 -> 1.7"},
    "query_time": {"m = 750 (sig=150)": "about 0.4 s", "range": "0.07 -> 0.37 s"},
    "recall": {"m 150 -> 750 (sig=150)": "about 80% -> 95%", "m = 450": "about 92%"},
    "average_precision": {
        "sig 50 / 200 / 250 (m=450)": "13% / 15% / below 13%",
        "m 150 -> 750 (sig=150)": "below 13% -> 14%",
    },
}


def config_to_dict(cfg: ExperimentConfig) -> dict:
    d = asdict(cfg)
    d["settings"] = [list(s) for s in cfg.settings]
    return d
