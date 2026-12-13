from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

FIGURES = [
    ("fig4_index_size", "Index size (MB)", [("index_size_mb", "LSH Forest")]),
    ("fig5_build_time", "Index build time (s)", [("build_time_s", "build")]),
    ("fig6_query_time", "Query time (ms)", [
        ("query_time_ms", "whole query"),
        ("query_minhash_ms", "build user MinHash"),
        ("query_lookup_ms", "LSH Forest lookup"),
        ("query_scoring_ms", "score neighbours' items"),
    ]),
    ("fig7_recall", "Recall", [
        ("recall_candidates", "candidates of 2k neighbours"),
        ("recall_index", "items of all indexed users"),
        ("recall_at_k", "top-k list"),
    ]),
    ("fig8_average_precision", "AveragePrecision@k", [("ap_at_k", "LSH")]),
]


def make_figures(summary: pd.DataFrame, default_sig: int, default_m: int, out_dir: str | Path) -> list[Path]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    lsh = summary[summary["method"] == "lsh"]
    pop = summary[summary["method"] == "popularity"]
    by_sig = lsh[lsh["indexed_users"] == default_m].sort_values("signature_length")
    by_m = lsh[lsh["signature_length"] == default_sig].sort_values("indexed_users")
    paths = []

    for name, ylabel, series in FIGURES:
        fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
        for ax, data, xcol, xlabel in (
            (axes[0], by_sig, "signature_length", f"Signature length (indexed users = {default_m})"),
            (axes[1], by_m, "indexed_users", f"Number of indexed users (signature = {default_sig})"),
        ):
            for col, label in series:
                if f"{col}_mean" not in data:
                    continue
                ax.errorbar(data[xcol], data[f"{col}_mean"], yerr=data[f"{col}_std"],
                            marker="o", capsize=3, label=label)
            if name == "fig8_average_precision" and not pop.empty:
                ax.axhline(pop["ap_at_k_mean"].iloc[0], color="gray", linestyle="--", label="popularity")
            ax.set_xlabel(xlabel)
            ax.grid(alpha=0.3)
        axes[0].set_ylabel(ylabel)
        if len(series) > 1 or name == "fig8_average_precision":
            axes[1].legend(fontsize=8)
        fig.tight_layout()
        path = out_dir / f"{name}.png"
        fig.savefig(path, dpi=130)
        plt.close(fig)
        paths.append(path)
    return paths
