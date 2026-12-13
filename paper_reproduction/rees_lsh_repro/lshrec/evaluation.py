from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Sequence

from .recommender import UserProfile


@dataclass(frozen=True)
class HoldOut:
    query: UserProfile
    hidden: frozenset[int]


def hold_out_most_common(profile: UserProfile, n_hidden: int = 5) -> HoldOut:
    if n_hidden < 1:
        raise ValueError("n_hidden must be >= 1.")
    totals = profile.item_action_totals()
    if len(totals) <= n_hidden:
        raise ValueError(
            f"User {profile.user_id} has {len(totals)} distinct items; need more than "
            f"{n_hidden} so some actions are left for the query."
        )
    ranked = sorted(totals.items(), key=lambda kv: (-kv[1], kv[0]))
    hidden = frozenset(p for p, _ in ranked[:n_hidden])
    return HoldOut(query=profile.without_items(hidden), hidden=hidden)


def precision_at_k(ranked: Sequence[int], relevant: Iterable[int], k: int) -> float:
    if k < 1:
        raise ValueError("k must be >= 1.")
    rel = set(relevant)
    return sum(1 for p in ranked[:k] if p in rel) / k


def recall_of(retrieved: Iterable[int], relevant: Iterable[int]) -> float:
    rel = set(relevant)
    if not rel:
        return 0.0
    return len(rel & set(retrieved)) / len(rel)


def average_precision_at_n(ranked: Sequence[int], relevant: Iterable[int], n: int) -> float:
    if n < 1:
        raise ValueError("n must be >= 1.")
    rel = set(relevant)
    hits = 0
    total = 0.0
    for k in range(1, n + 1):
        if k <= len(ranked) and ranked[k - 1] in rel:
            hits += 1
            total += hits / k
    return total / n
