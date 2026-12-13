from __future__ import annotations

import heapq
import pickle
import time
from dataclasses import dataclass, field
from typing import Callable, Iterable, Mapping, Sequence

import numpy as np
from datasketch import MinHash, MinHashLSHForest

from .data import BOUGHT, CART_ADDED, VISITED, iter_user_rows

PREFIX = {VISITED: "V", CART_ADDED: "C", BOUGHT: "B"}
PAPER_WEIGHTS = {VISITED: 1.0, CART_ADDED: 4.0, BOUGHT: 8.0}


@dataclass(frozen=True)
class UserProfile:
    user_id: int
    actions: tuple[tuple[int, int, int], ...]
    tokens: tuple[str, ...]
    scores: Mapping[int, float]
    items: frozenset[int]

    @staticmethod
    def from_actions(
        user_id: int,
        actions: Iterable[tuple[int, int, int]],
        weights: Mapping[int, float] = PAPER_WEIGHTS,
    ) -> "UserProfile":
        acts = tuple((int(p), int(e), int(c)) for p, e, c in actions if c > 0)
        tokens = tuple(sorted({f"{PREFIX[e]}:{p}" for p, e, _ in acts}))
        scores: dict[int, float] = {}
        for p, e, c in acts:
            scores[p] = scores.get(p, 0.0) + weights[e] * c
        return UserProfile(
            user_id=int(user_id),
            actions=acts,
            tokens=tokens,
            scores=scores,
            items=frozenset(p for p, _, _ in acts),
        )

    def item_action_totals(self) -> dict[int, int]:
        totals: dict[int, int] = {}
        for p, _, c in self.actions:
            totals[p] = totals.get(p, 0) + c
        return totals

    def without_items(self, removed: Iterable[int]) -> "UserProfile":
        removed = set(removed)
        return UserProfile.from_actions(
            self.user_id, (a for a in self.actions if a[0] not in removed)
        )


def build_profiles(interactions, weights: Mapping[int, float] = PAPER_WEIGHTS) -> dict[int, UserProfile]:
    profiles: dict[int, UserProfile] = {}
    for uid, prods, events, counts in iter_user_rows(interactions):
        profiles[uid] = UserProfile.from_actions(uid, zip(prods, events, counts), weights)
    return profiles


def _new_minhash(num_perm: int, seed: int) -> MinHash:
    try:
        return MinHash(num_perm=num_perm, seed=seed, scheme="legacy")
    except TypeError:
        return MinHash(num_perm=num_perm, seed=seed)


def build_minhash(tokens: Sequence[str], num_perm: int, seed: int = 1) -> MinHash:
    m = _new_minhash(num_perm, seed)
    if tokens:
        m.update_batch([t.encode("utf-8") for t in tokens])
    return m


@dataclass
class Recommendation:
    items: list[int]
    candidates: dict[int, float]
    neighbours: list[int]
    timings: dict[str, float] = field(default_factory=dict)


class LSHRecommender:
    def __init__(
        self,
        num_perm: int = 150,
        forest_trees: int = 8,
        seed: int = 1,
        neighbour_factor: int = 2,
    ) -> None:
        if num_perm < forest_trees:
            raise ValueError(f"num_perm ({num_perm}) must be >= forest_trees ({forest_trees}).")
        if neighbour_factor < 1:
            raise ValueError("neighbour_factor must be >= 1.")
        self.num_perm = num_perm
        self.forest_trees = forest_trees
        self.seed = seed
        self.neighbour_factor = neighbour_factor
        self.forest = MinHashLSHForest(num_perm=num_perm, l=forest_trees)
        self.indexed: dict[int, UserProfile] = {}
        self._is_built = False

    def build_index(
        self,
        users: Iterable[int],
        profiles: Mapping[int, UserProfile],
        m: int,
        is_relevant: Callable[[UserProfile], bool] | None = None,
    ) -> float:
        if self._is_built:
            raise RuntimeError("Index already built; create a new LSHRecommender.")
        if m < 1:
            raise ValueError("m must be >= 1.")
        t0 = time.perf_counter()
        for uid in users:
            prof = profiles[uid]
            if is_relevant is not None and not is_relevant(prof):
                continue
            if not prof.tokens:
                continue
            self.forest.add(uid, build_minhash(prof.tokens, self.num_perm, self.seed))
            self.indexed[uid] = prof
            if len(self.indexed) == m:
                break
        self.forest.index()
        self._is_built = True
        return time.perf_counter() - t0

    def index_size_bytes(self) -> int:
        return len(pickle.dumps(self.forest, protocol=pickle.HIGHEST_PROTOCOL))

    def indexed_items(self) -> set[int]:
        items: set[int] = set()
        for prof in self.indexed.values():
            items |= prof.items
        return items

    def recommend(self, user: UserProfile, k: int) -> Recommendation:
        if not self._is_built:
            raise RuntimeError("Call build_index() first.")
        if k < 1:
            raise ValueError("k must be >= 1.")
        if not user.tokens:
            return Recommendation(items=[], candidates={}, neighbours=[])

        t0 = time.perf_counter()
        mh = build_minhash(user.tokens, self.num_perm, self.seed)
        t1 = time.perf_counter()
        neighbours = list(self.forest.query(mh, self.neighbour_factor * k))
        t2 = time.perf_counter()

        seen = user.items
        table: dict[int, float] = {}
        for nb in neighbours:
            for item, score in self.indexed[nb].scores.items():
                if item not in seen:
                    table[item] = table.get(item, 0.0) + score

        best = heapq.nlargest(k, table.items(), key=lambda kv: (kv[1], -kv[0]))
        t3 = time.perf_counter()
        return Recommendation(
            items=[p for p, _ in best], candidates=table, neighbours=neighbours,
            timings={"minhash": t1 - t0, "lookup": t2 - t1, "scoring": t3 - t2},
        )


class PopularityRecommender:
    def __init__(self, profiles: Mapping[int, UserProfile], users: Iterable[int]) -> None:
        totals: dict[int, float] = {}
        for uid in users:
            for item, s in profiles[uid].scores.items():
                totals[item] = totals.get(item, 0.0) + s
        self.ranked = [p for p, _ in sorted(totals.items(), key=lambda kv: (-kv[1], kv[0]))]

    def recommend(self, user: UserProfile, k: int) -> list[int]:
        out = []
        for p in self.ranked:
            if p not in user.items:
                out.append(p)
                if len(out) == k:
                    break
        return out


def exact_jaccard(a: Iterable[str], b: Iterable[str]) -> float:
    a, b = set(a), set(b)
    if not a and not b:
        return 0.0
    return len(a & b) / len(a | b)


def summarise_neighbour_quality(
    recommender: LSHRecommender, user: UserProfile, n: int
) -> dict[str, float]:
    exact = sorted(
        recommender.indexed.values(),
        key=lambda p: (-exact_jaccard(user.tokens, p.tokens), p.user_id),
    )[:n]
    exact_ids = {p.user_id for p in exact}
    mh = build_minhash(user.tokens, recommender.num_perm, recommender.seed)
    approx = set(recommender.forest.query(mh, n))
    return {
        "neighbour_recall": len(exact_ids & approx) / max(len(exact_ids), 1),
        "mean_exact_jaccard": float(np.mean([exact_jaccard(user.tokens, p.tokens) for p in exact])) if exact else 0.0,
    }
