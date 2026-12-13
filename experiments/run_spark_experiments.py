import json
import os
import resource
import sys
import time

import duckdb
import numpy as np
import pandas as pd

import config
from config import (BAND_SETTINGS, BETA, BETAS, CANDIDATES, DATASET, EVENT_NAMES, EVENT_TOKENS, EVENTS,
                    EXACT_NEIGHBOUR_USERS, EXAMPLES_PER_TARGET, INTENT_FROM, K, LIGHT_MAX, LIGHT_MIN, LIST_LEN,
                    LSH_TREES, MAX_ITEMS, MAX_TEST_USERS, MIN_ITEMS, NEIGHBOURS, PAPER_TOKENS, PAPER_WEIGHTING, RANK_K,
                    RECENT_FIRST, REPETITIONS, SAMPLE, SCALING_CORES, SCALING_FRACTIONS, SEED, SIGNATURE,
                    SIGNATURE_LENGTHS, SPARK_BAND_ROWS, SPARK_CORES, SPARK_MAX_BUCKET, SPARK_OUT_DIR,
                    TEST_FRACTION, TOKEN_SCHEMES, TOKENS, WEIGHTING, WEIGHTINGS)
from utils import lsh, spark_lsh
from utils.kg import KG

OUT_DIR = SPARK_OUT_DIR
EXPERIMENTS = ["signature", "bands", "actions", "main", "timing", "scaling"]


class Data:
    def __init__(self):
        t0 = time.time()
        sample = f"WHERE user_id % {round(1 / SAMPLE)} = 0" if SAMPLE < 1 else ""
        if DATASET == "amazon":
            inter = duckdb.connect().execute(f"""
                SELECT user_id, product_id, event, count, ts FROM '{EVENTS}' {sample}
                ORDER BY user_id, product_id""").df()
        else:
            inter = duckdb.connect().execute(f"""
                SELECT user_id, product_id,
                       CASE event_type WHEN 'view' THEN 0 WHEN 'cart' THEN 1 ELSE 2 END::TINYINT AS event,
                       count(*)::INTEGER AS count
                FROM '{EVENTS}' {sample} GROUP BY ALL ORDER BY user_id, product_id, event""").df()
        self.users = np.sort(inter["user_id"].unique())
        self.items = np.sort(inter["product_id"].unique())
        inter["u"] = np.searchsorted(self.users, inter["user_id"]).astype(np.int32)
        inter["item"] = np.searchsorted(self.items, inter["product_id"]).astype(np.int32)
        self.inter = inter.drop(columns=["user_id", "product_id"])
        self.n_users, self.n_items = len(self.users), len(self.items)

        distinct = np.bincount(self.inter[["u", "item"]].drop_duplicates()["u"], minlength=self.n_users)
        self.eligible = np.flatnonzero((distinct >= MIN_ITEMS) & (distinct <= MAX_ITEMS))
        self.light = np.flatnonzero((distinct >= LIGHT_MIN) & (distinct <= LIGHT_MAX))
        self.has_intent = np.zeros(self.n_users, bool)
        self.has_intent[self.inter.loc[self.inter["event"] >= INTENT_FROM, "u"]] = True
        self.is_eligible = np.zeros(self.n_users, bool)
        self.is_eligible[self.eligible] = True

        self.h_paper = np.stack([lsh.token_hash([f"{p}:{i}" for i in self.items]) for p in EVENT_TOKENS])
        self.h_item = lsh.token_hash([f"I:{i}" for i in self.items])
        self.h_intent = lsh.token_hash([f"X:{i}" for i in self.items])
        self.kg = KG(self.items)

        self.scores = {}
        rng = np.random.default_rng(SEED)
        n_test = round(TEST_FRACTION * len(self.eligible))
        self.val = (rng.choice(self.eligible, n_test, replace=False), rng.choice(self.light, MAX_TEST_USERS, replace=False))
        self.load_s = time.time() - t0
        os.makedirs(OUT_DIR, exist_ok=True)
        with open(os.path.join(OUT_DIR, "data_stats.json"), "w", encoding="utf-8") as f:
            json.dump({"rows": len(inter), "shoppers": self.n_users, "products": self.n_items,
                       "eligible": len(self.eligible), "light": len(self.light),
                       "with_cart_or_buy": int(self.has_intent.sum()), "load_s": self.load_s}, f, indent=1)
        print(f"Loaded {len(inter):,} rows, {self.n_users:,} shoppers ({len(self.eligible):,} with "
              f"{MIN_ITEMS}-{MAX_ITEMS} products, {len(self.light):,} light), {self.n_items:,} products "
              f"({time.time() - t0:.0f} s)")

    def score_matrix(self, weighting):
        if weighting not in self.scores:
            i = self.inter
            w = lsh.action_weights(i["event"].to_numpy(), i["count"].to_numpy(), *WEIGHTINGS[weighting])
            self.scores[weighting] = lsh.score_matrix(i["u"], i["item"], w, self.n_users, self.n_items)
        return self.scores[weighting]

    def tokens(self, rows, scheme, with_kg=False):
        u, it, ev = rows["u"].to_numpy(), rows["item"].to_numpy(), rows["event"].to_numpy()
        parts = [(u, self.h_paper[ev, it] if scheme == "paper" else self.h_item[it])]
        if scheme == "item+intent":
            s = ev >= INTENT_FROM
            parts.append((u[s], self.h_intent[it[s]]))
        if with_kg:
            for has, h in self.kg.tokens:
                s = has[it]
                parts.append((u[s], h[it[s]]))
        return np.concatenate([p[0] for p in parts]), np.concatenate([p[1] for p in parts])

    def signatures(self, rows, scheme, with_kg, length, name):
        return spark_lsh.signatures(*self.tokens(rows, scheme, with_kg), length, name)

    def split(self, rep):
        if rep == "val":
            test, light = self.val
        else:
            rng = np.random.default_rng(SEED + 1 + rep)
            test = rng.choice(np.setdiff1d(self.eligible, self.val[0]), len(self.val[0]), replace=False)
            light = rng.choice(np.setdiff1d(self.light, self.val[1]), MAX_TEST_USERS, replace=False)
        train = np.setdiff1d(self.eligible, test)
        targets = {"paper": test[:MAX_TEST_USERS], "intent": test[self.has_intent[test]][:MAX_TEST_USERS], "light": light}
        return train, np.concatenate([test, light]), targets

    def holdout(self, users, target):
        rows = self.inter[self.inter["u"].isin(users)]
        total = ("ts", "max") if RECENT_FIRST else ("count", "sum")
        t = rows.groupby(["u", "item"], as_index=False).agg(total=total, intent=("event", "max"))
        if target == "intent":
            t = t[t["intent"] >= INTENT_FROM]
        hidden = t.sort_values(["u", "total", "item"], ascending=[True, False, True]).groupby("u").head(
            1 if target == "light" else 5)
        keep = ~pd.MultiIndex.from_frame(rows[["u", "item"]]).isin(pd.MultiIndex.from_frame(hidden[["u", "item"]]))
        return rows[keep], hidden.groupby("u")["item"].apply(set).to_dict()


def neighbour_lists(train, full, queries, candidates=NEIGHBOURS, **settings):
    return spark_lsh.neighbour_lists(train, full, queries, candidates, NEIGHBOURS, **settings)


def forest_neighbour_lists(train, full, queries, candidates=NEIGHBOURS):
    keys, sigs = full
    pos = np.searchsorted(keys, train)
    t0 = time.time()
    forest = lsh.build_forest(keys[pos], sigs[pos])
    build_s = time.time() - t0
    out, lookup = [], []
    for qkeys, qsigs in queries:
        out.append({})
        for u, s in zip(qkeys, qsigs):
            t = time.perf_counter()
            nb = lsh.neighbours(forest, s, candidates)
            if candidates > NEIGHBOURS:
                nb = lsh.rerank(nb, s, sigs[np.searchsorted(keys, nb)], NEIGHBOURS)
            out[-1][u] = nb
            lookup.append(time.perf_counter() - t)
    info = {"build_s": build_s, "lookup_ms": 1000 * np.mean(lookup), "lookup_s": np.sum(lookup),
            "index_mb": len(train) * LSH_TREES * (sigs.shape[1] // LSH_TREES) * 8 / 1e6}
    del forest
    return out, info


def normalise(x):
    m = x.max()
    return x / m if m > 0 else x


class Scorer:
    def __init__(self, kg):
        self.kg, self.rows = kg, {}
        self.head = set(np.argsort(-kg.popularity)[: len(kg.popularity) // 10])

    def add(self, method, ranked, hidden, seconds=0.0):
        r = self.rows.setdefault(method, {"ap": [], "p": [], "r": [], "items": [], "ms": []})
        top = list(ranked[:K])
        hits, ap = 0, 0.0
        for i, item in enumerate(top, 1):
            if item in hidden:
                hits += 1
                ap += hits / i
        r["ap"].append(ap / K)
        r["p"].append(hits / K)
        r["r"].append(hits / len(hidden))
        r["items"].extend(top)
        r["ms"].append(1000 * seconds)
        gains = np.array([item in hidden for item in ranked[:max(RANK_K, default=0)]], float)
        discount = 1 / np.log2(np.arange(2, len(gains) + 2))
        for k in RANK_K:
            ideal = (1 / np.log2(np.arange(2, min(len(hidden), k) + 2))).sum()
            r.setdefault(f"Recall@{k}", []).append(gains[:k].sum() / len(hidden))
            r.setdefault(f"NDCG@{k}", []).append((gains[:k] * discount[:k]).sum() / ideal)

    def table(self, n_items):
        out = []
        for method, r in self.rows.items():
            items = r["items"]
            row = {"method": method, "AP@5": np.mean(r["ap"]), "P@5": np.mean(r["p"]),
                   "Recall@5": np.mean(r["r"]), "coverage": len(set(items)) / n_items,
                   "long_tail": np.mean([i not in self.head for i in items]) if items else 0.0,
                   "scoring_ms": np.mean(r["ms"]), "test_users": len(r["ap"])}
            for k in RANK_K:
                if k != K:
                    row[f"Recall@{k}"] = np.mean(r[f"Recall@{k}"])
            for k in RANK_K:
                row[f"NDCG@{k}"] = np.mean(r[f"NDCG@{k}"])
            out.append(row)
        return pd.DataFrame(out)


def timed(fn, *args):
    t = time.perf_counter()
    out = fn(*args)
    return out, time.perf_counter() - t


def save(df, name, title, notes=""):
    os.makedirs(OUT_DIR, exist_ok=True)
    df.to_csv(os.path.join(OUT_DIR, f"{name}.csv"), index=False)
    fmt = df.copy()
    for c in fmt.columns:
        if c in ("AP@5", "P@5", "Recall@5", "coverage", "long_tail", "neighbour_recall@10") or c.endswith("AP@5") \
                or c.startswith(("Recall@", "NDCG@")):
            fmt[c] = fmt[c].map(lambda v: f"{100 * v:.2f}%")
        elif fmt[c].dtype.kind == "f":
            fmt[c] = fmt[c].map(lambda v: f"{v:.3f}")
    table = ["| " + " | ".join(fmt.columns) + " |", "|" + "---|" * len(fmt.columns)]
    table += ["| " + " | ".join(str(v) for v in row) + " |" for row in fmt.itertuples(index=False)]
    text = f"# {title}\n\n{notes}\n\n" + "\n".join(table) + "\n"
    with open(os.path.join(OUT_DIR, f"{name}.md"), "w", encoding="utf-8") as f:
        f.write(text)
    print(text)


def peak_gb():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9


def exact_neighbours(d, train, visible, query_users):
    import scipy.sparse as sp
    def binary(rows):
        return sp.csr_matrix((np.ones(len(rows), np.float32), (rows["u"], rows["event"].astype(np.int64) * d.n_items + rows["item"])),
                             shape=(d.n_users, 3 * d.n_items))
    t = d.inter[d.inter["u"].isin(train)]
    xt, xq = binary(t), binary(visible[visible["u"].isin(query_users)])
    size_t, size_q = np.asarray(xt.sum(1)).ravel(), np.asarray(xq.sum(1)).ravel()
    out = {}
    for u in query_users:
        inter = (xq[u] @ xt.T).tocoo()
        jac = inter.data / (size_q[u] + size_t[inter.col] - inter.data)
        best = np.argsort(-jac)[:NEIGHBOURS]
        out[u] = (dict(zip(inter.col, jac)), jac[best].mean())
    return out


def paper_setup(d):
    train, test_all, targets = d.split(0)
    d.kg.fit_behaviour(d.inter[~np.isin(d.inter["u"], test_all)])
    users = targets["paper"]
    visible, hidden = d.holdout(users, "paper")
    exact = exact_neighbours(d, train, visible, users[:EXACT_NEIGHBOUR_USERS])
    seen = visible.groupby("u")["item"].apply(np.unique).to_dict()
    return train, users, visible, hidden, exact, seen


def neighbour_quality(d, nbs, users, exact, scores, seen, hidden):
    sc = Scorer(d.kg)
    for u in users:
        sc.add("lsh", lsh.top_k(lsh.neighbour_scores(scores, nbs[u]), seen[u], K), hidden[u])
    found = [len(set(nbs[u]) & set(sorted(exact[u][0], key=exact[u][0].get, reverse=True)[:NEIGHBOURS])) / NEIGHBOURS
             for u in exact]
    jac_found = [np.mean([exact[u][0].get(n, 0.0) for n in nbs[u]]) if nbs[u] else 0.0 for u in exact]
    m = sc.table(d.n_items).iloc[0]
    return {"neighbour_recall@10": np.mean(found), "jaccard_found": np.mean(jac_found),
            "jaccard_exact": np.mean([exact[u][1] for u in exact]),
            "AP@5": m["AP@5"], "P@5": m["P@5"], "Recall@5": m["Recall@5"]}


def experiment_signature(d):
    train, users, visible, hidden, exact, seen = paper_setup(d)
    full = d.signatures(d.inter[d.is_eligible[d.inter["u"]]], "paper", False, max(SIGNATURE_LENGTHS), "full_paper")
    query = d.signatures(visible, "paper", False, max(SIGNATURE_LENGTHS), "query_paper")
    scores = d.score_matrix(PAPER_WEIGHTING)

    rows = []
    for length, candidates in [(n, c) for n in SIGNATURE_LENGTHS for c in (NEIGHBOURS, CANDIDATES)]:
        (nbs,), info = neighbour_lists(train, full.prefix(length), [query.prefix(length)], candidates)
        rows.append({"signature": length, "bands": length // SPARK_BAND_ROWS, "ranked_by": "shared bands" if candidates == NEIGHBOURS
                     else f"top {CANDIDATES} reranked", "candidates_per_query": info["candidates_per_query"],
                     "index_MB": info["index_mb"], "build_s": info["build_s"], "lookup_ms": info["lookup_ms"],
                     **neighbour_quality(d, nbs, users, exact, scores, seen, hidden),
                     "peak_GB": peak_gb(), "spark_GB": spark_lsh.jvm_gb()})
        print(rows[-1])
    save(pd.DataFrame(rows), "signature_study", "Signature length (paper method, LSH on Spark)",
         f"{len(train):,} indexed shoppers, {len(users):,} test shoppers (paper target), "
         f"exact neighbours for {len(exact)} of them. Bands of {SPARK_BAND_ROWS} values, buckets with more than "
         f"{SPARK_MAX_BUCKET} shoppers skipped. index_MB = band index on disk (parquet).\n"
         f"ranked_by 'shared bands': the {NEIGHBOURS} candidates sharing the most bands (LSH answer as is, like the "
         f"paper's forest answer); 'top {CANDIDATES} reranked': the {CANDIDATES} best by shared bands, then the "
         f"{NEIGHBOURS} with the most agreeing signature values are kept.\n"
         f"lookup_ms = Spark time for the whole batch of queries / number of queries. "
         f"peak_GB = Python process, spark_GB = Spark's Java process.")


def experiment_bands(d):
    train, users, visible, hidden, exact, seen = paper_setup(d)
    full = d.signatures(d.inter[d.is_eligible[d.inter["u"]]], "paper", False, SIGNATURE, "full_paper")
    query = d.signatures(visible, "paper", False, SIGNATURE, "query_paper")
    scores = d.score_matrix(PAPER_WEIGHTING)

    rows = []
    for values, cap in BAND_SETTINGS:
        (nbs,), info = neighbour_lists(train, full, [query], CANDIDATES, rows=values, max_bucket=cap)
        rows.append({"values_per_band": values, "bands": SIGNATURE // values, "bucket_cap": cap,
                     "candidates_per_query": info["candidates_per_query"],
                     "queries_with_neighbours": info["queries_with_neighbours"],
                     "index_MB": info["index_mb"], "build_s": info["build_s"], "lookup_ms": info["lookup_ms"],
                     **neighbour_quality(d, nbs, users, exact, scores, seen, hidden),
                     "spark_GB": spark_lsh.jvm_gb()})
        print(rows[-1])
    save(pd.DataFrame(rows), "bands_study", "Spark LSH settings: values per band and bucket cap",
         f"Signature {SIGNATURE}, paper tokens, top {CANDIDATES} by shared bands reranked to {NEIGHBOURS}. "
         f"{len(train):,} indexed shoppers, {len(users):,} queries (paper target), exact neighbours for {len(exact)}.\n"
         "Fewer values per band = bands match more easily = more candidates (better neighbours, slower). "
         "bucket_cap: buckets holding more train shoppers are skipped.")


def experiment_actions(d):
    train, test_all, targets = d.split(0)
    d.kg.fit_behaviour(d.inter[~np.isin(d.inter["u"], test_all)])
    holdouts = {t: d.holdout(targets[t], t) for t in ("paper", "intent")}
    rows = []
    for scheme in TOKEN_SCHEMES:
        full = d.signatures(d.inter[d.is_eligible[d.inter["u"]]], scheme, False, SIGNATURE, "full_actions")
        queries = {t: d.signatures(v, scheme, False, SIGNATURE, f"query_actions_{t}") for t, (v, _) in holdouts.items()}
        nbs = dict(zip(queries, neighbour_lists(train, full, list(queries.values()), CANDIDATES)[0]))
        for target, (visible, hidden) in holdouts.items():
            seen = visible.groupby("u")["item"].apply(np.unique).to_dict()
            for weighting in WEIGHTINGS:
                sc = Scorer(d.kg)
                for u in targets[target]:
                    sc.add(weighting, lsh.top_k(lsh.neighbour_scores(d.score_matrix(weighting), nbs[target][u]), seen[u], K), hidden[u])
                m = sc.table(d.n_items).iloc[0]
                rows.append({"tokens": scheme, "weights": weighting, "target": target,
                             "AP@5": m["AP@5"], "P@5": m["P@5"], "Recall@5": m["Recall@5"]})
                print(rows[-1])
    df = pd.DataFrame(rows)
    wide = df.pivot_table(index=["tokens", "weights"], columns="target", values="AP@5", sort=False).reset_index()
    wide.columns = [f"{c} AP@5" if c in ("paper", "intent") else c for c in wide.columns]
    if DATASET == "amazon":
        title, notes = ("Star ratings: MinHash tokens x scoring weights (AP@5)",
                        "tokens: item = one I: token per rated product (the paper: every rating is a buy); "
                        "paper = D:/N:/L: + product (1-2 / 3 / 4-5 stars); item+intent = I: for every product "
                        "plus X: for products rated 4-5 stars.\nweights: what a neighbour's rating of 1-2 / 3 / 4 / 5 "
                        "stars adds to a product.")
    else:
        title, notes = ("Views, carts and buys: MinHash tokens x scoring weights (AP@5)",
                        "tokens: paper = V:/C:/B: per item; item = one I: token per item touched; "
                        "item+intent = I: for every item plus X: for carted/bought items.\n"
                        "weights: how a neighbour's actions on an item add up.")
    save(wide, "actions_study", title, notes)
    df.to_csv(os.path.join(OUT_DIR, "actions_study_long.csv"), index=False)


def methods_for_user(d, u, visible_items, w_items, seen, nbs, s_paper, s_ours, pop):
    lsh_paper, t1 = timed(lsh.neighbour_scores, s_paper, nbs["paper"][u])
    lsh_ours, t2 = timed(lsh.neighbour_scores, s_ours, nbs["ours"][u])
    lsh_a, t3 = timed(lsh.neighbour_scores, s_ours, nbs["kg"][u])
    kgs, t4 = timed(d.kg.scores, visible_items, w_items)
    out = {
        "Popularity": timed(lsh.top_k, pop, seen, LIST_LEN),
        "Paper LSH": (lsh.top_k(lsh_paper, seen, LIST_LEN), t1),
        "LSH, our action use": (lsh.top_k(lsh_ours, seen, LIST_LEN), t2),
        "KG only": (lsh.top_k(kgs, seen, LIST_LEN), t4),
        "LSH + KG tokens (A)": (lsh.top_k(lsh_a, seen, LIST_LEN), t3),
    }
    for beta in BETAS:
        out[f"LSH + KG scoring (B) β={beta}"] = (lsh.top_k(normalise(lsh_ours) + beta * normalise(kgs), seen, LIST_LEN), t2 + t4)
        out[f"LSH + KG (A+B) β={beta}"] = (lsh.top_k(normalise(lsh_a) + beta * normalise(kgs), seen, LIST_LEN), t3 + t4)
    return out


CONFIGS = {"paper": (PAPER_TOKENS, False, NEIGHBOURS), "ours": (TOKENS, False, CANDIDATES), "kg": (TOKENS, True, CANDIDATES)}


def run_rep(d, rep, full, keep_examples=False):
    train, test_all, targets = d.split(rep)
    d.kg.fit_behaviour(d.inter[~np.isin(d.inter["u"], test_all)])
    s_paper, s_ours = d.score_matrix(PAPER_WEIGHTING), d.score_matrix(WEIGHTING)
    pop = np.asarray(s_paper.sum(axis=0) - s_paper[test_all].sum(axis=0)).ravel()

    holdouts = {t: d.holdout(targets[t], t) for t in targets}
    nbs, lookups, done, query_sigs = {}, {}, {}, {}
    for name, setup in CONFIGS.items():
        if setup not in done:
            if setup[:2] not in query_sigs:
                query_sigs[setup[:2]] = [d.signatures(v, *setup[:2], SIGNATURE, f"query_{setup[0]}_kg{int(setup[1])}_{t}")
                                          for t, (v, _) in holdouts.items()]
            done[setup] = neighbour_lists(train, full[setup[:2]], query_sigs[setup[:2]], setup[2])
            print(f"  {name}: Spark LSH index {done[setup][1]['build_s']:.0f} s, "
                  f"{done[setup][1]['lookup_s']:.0f} s for all queries")
        nbs[name] = dict(zip(holdouts, done[setup][0]))
        lookups[name] = done[setup][1]["lookup_ms"]

    tables, examples = [], []
    for target, (visible, hidden) in holdouts.items():
        sc = Scorer(d.kg)
        groups = dict(tuple(visible.groupby("u")))
        for n, u in enumerate(targets[target]):
            g = groups[u]
            w = lsh.action_weights(g["event"].to_numpy(), g["count"].to_numpy(), *WEIGHTINGS[WEIGHTING])
            seen = np.unique(g["item"].to_numpy())
            nb = {name: nbs[name][target] for name in nbs}
            recs = methods_for_user(d, u, g["item"].to_numpy(), w, seen, nb, s_paper, s_ours, pop)
            for method, (ranked, sec) in recs.items():
                extra = lookups["kg" if "(A" in method else "paper" if method == "Paper LSH" else "ours"] / 1000 \
                    if "LSH" in method else 0.0
                sc.add(method, ranked, hidden[u], sec + extra)
            if keep_examples and n < EXAMPLES_PER_TARGET:
                examples.append((target, u, g, hidden[u], recs, {name: nb[name][u] for name in nb}))
        t = sc.table(d.n_items)
        t.insert(0, "target", target)
        tables.append(t)
    out = pd.concat(tables)
    out.insert(0, "rep", rep)
    return out, examples


def experiment_main(d):
    eligible_rows = d.inter[d.is_eligible[d.inter["u"]]]
    full = {c[:2]: d.signatures(eligible_rows, *c[:2], SIGNATURE, f"full_{c[0]}_kg{int(c[1])}")
            for c in set(CONFIGS.values())}

    val, _ = run_rep(d, "val", full)
    best = {}
    for target, g in val.groupby("target"):
        for base in ("LSH + KG scoring (B)", "LSH + KG (A+B)"):
            cand = g[g["method"].str.startswith(base)]
            best[(target, base)] = cand.loc[cand["AP@5"].idxmax(), "method"]
    print("β chosen on validation shoppers:", best)

    reps, examples = [], []
    for rep in range(REPETITIONS):
        r, ex = run_rep(d, rep, full, keep_examples=rep == REPETITIONS - 1)
        reps.append(r)
        examples = ex or examples
        print(f"repetition {rep + 1}/{REPETITIONS} done, peak memory {peak_gb():.1f} GB")
    per_rep = pd.concat(reps)

    def chosen(row):
        if " β=" not in row["method"]:
            return True
        base = row["method"].split(" β=")[0]
        return best[(row["target"], base)] == row["method"]
    per_rep = per_rep[per_rep.apply(chosen, axis=1)]
    per_rep.to_csv(os.path.join(OUT_DIR, "main_per_rep.csv"), index=False)

    cols = ["AP@5", "P@5", "Recall@5"] + [f"Recall@{k}" for k in RANK_K if k != K] \
        + [f"NDCG@{k}" for k in RANK_K] + ["coverage", "long_tail", "scoring_ms"]
    summary = per_rep.groupby(["target", "method"], sort=False)[cols].mean().reset_index()
    std = per_rep.groupby(["target", "method"], sort=False)["AP@5"].std().values
    summary.insert(3, "AP@5 std", std)
    save(summary, "main_results", "All methods (mean of repetitions, LSH on Spark)",
         f"{REPETITIONS} repetitions, up to {MAX_TEST_USERS:,} test shoppers per target, signature {SIGNATURE}, "
         f"tokens '{TOKENS}', weights '{WEIGHTING}'. β for B and A+B chosen on separate validation shoppers. "
         "scoring_ms = LSH lookup + scoring + ranking per shopper (MinHash of the query not included); "
         "the Spark lookup is the batch time divided by the number of queries.\n"
         f"AP@5, P@5, Recall@5, coverage and long_tail use the top {K}; Recall@k and NDCG@k the top k of the "
         f"same ranked list (k = {RANK_K}).")
    write_examples(d, examples, best)
    write_demo(d, examples, best)


def write_examples(d, examples, best):
    lines = ["# Example recommendations\n",
             "Products hidden from a test shopper (expected) next to what the paper's LSH and our method "
             "(LSH + KG scoring, B) recommend. ✅ = one of the expected products. "
             "These are the first test shoppers of the last repetition, not picked by hand.\n"]
    names = {"paper": "paper target (5 most-used products hidden)",
             "intent": "intent target (carted/bought products hidden)",
             "light": "light shopper (3-9 products, 1 hidden)"}
    if DATASET == "amazon":
        names = {"paper": "paper target (5 most recent products hidden)",
                 "intent": "intent target (most recent products rated 4-5 stars hidden)",
                 "light": "light shopper (5-9 products, the most recent hidden)"}
    for target, u, g, hidden, recs, _ in examples:
        ours = best[(target, "LSH + KG scoring (B)")]
        paper_recs, our_recs = list(recs["Paper LSH"][0][:K]), list(recs[ours][0][:K])
        hist = g.groupby("item").agg(event=("event", "max"), count=("count", "sum")).sort_values(
            ["event", "count"], ascending=False).head(6)
        lines.append(f"\n## Shopper {d.users[u]} — {names[target]}\n")
        lines.append("**What the shopper did (visible, top 6):** " + "; ".join(
            f"{d.kg.label[i]} ({EVENT_NAMES[e]}" + ("" if RECENT_FIRST else f", {c} actions") + ")"
            for i, (e, c) in hist.iterrows()) + "\n")
        lines.append(f"Hits: paper LSH {len(set(paper_recs) & hidden)}/{len(hidden)}, "
                     f"ours {len(set(our_recs) & hidden)}/{len(hidden)}\n")
        lines.append("| # | Expected (hidden) | Paper LSH | Ours: " + ours + " |\n|---|---|---|---|")
        exp = sorted(hidden)

        def cell(items, i, mark=True):
            if i >= len(items):
                return "—"
            return ("✅ " if mark and items[i] in hidden else "") + f"{d.items[items[i]]} {d.kg.label[items[i]]}"
        for i in range(K):
            lines.append(f"| {i + 1} | {cell(exp, i, False)} | {cell(paper_recs, i)} | {cell(our_recs, i)} |")
    with open(os.path.join(OUT_DIR, "examples.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


def write_demo(d, examples, best):
    action = dict(enumerate(EVENT_NAMES))
    names = {"paper": "5 most-used products hidden", "intent": "carted/bought products hidden",
             "light": "light shopper (3-9 products), 1 hidden"}

    def product(i, hidden=()):
        return {"product_id": int(d.items[i]), "label": str(d.kg.label[i]), "hit": bool(i in hidden)}

    out = []
    for target, u, g, hidden, recs, nbs in examples:
        hist = g.groupby("item").agg(event=("event", "max"), count=("count", "sum")).sort_values(
            ["event", "count"], ascending=False)
        mine = set(g["item"])
        neighbours = []
        for nb in nbs["ours"]:
            theirs = set(d.inter.loc[d.inter["u"] == nb, "item"])
            neighbours.append({"shopper_id": int(d.users[nb]), "products": len(theirs),
                               "shared_with_shopper": len(mine & theirs),
                               "has_hidden": [product(i) for i in theirs & hidden]})
        methods = ["Popularity", "Paper LSH", "LSH, our action use", "KG only",
                   best[(target, "LSH + KG scoring (B)")], best[(target, "LSH + KG (A+B)")]]
        out.append({"target": target, "target_name": names[target], "shopper_id": int(d.users[u]),
                    "history": [{**product(i), "action": action[e], "count": int(c)} for i, (e, c) in hist.iterrows()],
                    "hidden": [product(i) for i in sorted(hidden)],
                    "neighbours": neighbours,
                    "recommendations": {m: [product(i, hidden) for i in recs[m][0][:K]] for m in methods}})
    with open(os.path.join(OUT_DIR, "demo_examples.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)


def experiment_timing(d):
    stages = []

    def record(name, seconds, runs_on="Python", shoppers=None):
        stages.append({"stage": name, "runs_on": runs_on, "seconds": seconds,
                       "ms_per_shopper": 1000 * seconds / shoppers if shoppers else np.nan,
                       "python_peak_GB": peak_gb(), "spark_GB": spark_lsh.jvm_gb()})
        print(stages[-1])

    def stage(name, fn, *args, runs_on="Python", shoppers=None):
        out, seconds = timed(fn, *args)
        record(name, seconds, runs_on, shoppers)
        return out

    record("load data (DuckDB) + KG catalog (Neo4j)", d.load_s)
    train, test_all, targets = d.split(0)
    users = targets["paper"]
    stage("KG behaviour facts (popularity, COMPLEMENTS)", d.kg.fit_behaviour, d.inter[~np.isin(d.inter["u"], test_all)])
    d.scores.pop(WEIGHTING, None)
    scores = stage("score matrix (shopper x product)", d.score_matrix, WEIGHTING)
    visible, hidden = d.holdout(users, "paper")
    eligible_rows = d.inter[d.is_eligible[d.inter["u"]]]
    tok = stage("token sets of all indexed shoppers", d.tokens, eligible_rows, TOKENS)
    qtok = d.tokens(visible, TOKENS)
    n_all = len(np.unique(tok[0]))

    full = stage("MinHash, all shoppers", spark_lsh.signatures, *tok, SIGNATURE, "timing_full", runs_on="Spark", shoppers=n_all)
    query = stage("MinHash, query shoppers", spark_lsh.signatures, *qtok, SIGNATURE, "timing_query", runs_on="Spark",
                  shoppers=len(users))
    (nbs,), info = neighbour_lists(train, full, [query], CANDIDATES)
    record("LSH index build (bands of train shoppers)", info["build_s"], "Spark", len(train))
    record("neighbour search (all queries, one batch)", info["lookup_s"], "Spark", len(users))

    groups = dict(tuple(visible.groupby("u")))
    t_lsh = t_kg = t_rank = 0.0
    for u in users:
        g = groups[u]
        w = lsh.action_weights(g["event"].to_numpy(), g["count"].to_numpy(), *WEIGHTINGS[WEIGHTING])
        seen = np.unique(g["item"].to_numpy())
        a, s1 = timed(lsh.neighbour_scores, scores, nbs[u])
        b, s2 = timed(d.kg.scores, g["item"].to_numpy(), w)
        _, s3 = timed(lambda: lsh.top_k(normalise(a) + BETA * normalise(b), seen, K))
        t_lsh, t_kg, t_rank = t_lsh + s1, t_kg + s2, t_rank + s3
    record("per query: LSH score from neighbours", t_lsh, "Python", len(users))
    record("per query: KG score", t_kg, "Python", len(users))
    record("per query: combine + rank top 5", t_rank, "Python", len(users))
    save(pd.DataFrame(stages), "timing_study", "Time and memory of every stage (LSH on Spark)",
         f"Split 0, paper target: {len(train):,} indexed shoppers, {len(users):,} query shoppers, signature {SIGNATURE}, "
         f"tokens '{TOKENS}', top {CANDIDATES} reranked to {NEIGHBOURS}, Spark local[{SPARK_CORES}].\n"
         "python_peak_GB = peak of the Python process so far; spark_GB = Spark's Java process right after the stage.")

    (keys, sigs), minhash_s = timed(lsh.minhash, *tok, SIGNATURE)
    (qk, qs), _ = timed(lsh.minhash, *qtok, SIGNATURE)
    (fnbs,), finfo = forest_neighbour_lists(train, (keys, sigs), [(qk, qs)], CANDIDATES)
    hk, hs = full.head(5000)
    same = bool(np.array_equal(hs, sigs[np.searchsorted(keys, hk)]))
    exact = exact_neighbours(d, train, visible, users[:EXACT_NEIGHBOUR_USERS])
    seen = visible.groupby("u")["item"].apply(np.unique).to_dict()
    spark_minhash = next(s["seconds"] for s in stages if s["stage"] == "MinHash, all shoppers")
    rows = []
    for name, nb_lists, mh, inf in [("numpy + datasketch LSH Forest (original)", fnbs, minhash_s, finfo),
                                    ("Spark banded LSH (this copy)", nbs, spark_minhash, info)]:
        rows.append({"LSH": name, "minhash_all_s": mh, "index_build_s": inf["build_s"],
                     "search_all_queries_s": inf["lookup_s"], "ms_per_query": inf["lookup_ms"],
                     **neighbour_quality(d, nb_lists, users, exact, scores, seen, hidden)})
        print(rows[-1])
    del keys, sigs
    save(pd.DataFrame(rows), "lsh_compare", "Spark LSH vs the original numpy + datasketch LSH",
         f"Same split, same {len(users):,} query shoppers, same signatures (Spark == numpy on 5,000 checked: {same}), "
         f"top {CANDIDATES} candidates reranked to {NEIGHBOURS}, weights '{WEIGHTING}'. "
         f"neighbour_recall@10 / jaccard against exact Jaccard neighbours of {len(exact)} shoppers.\n"
         "The forest answers one query at a time in memory; Spark answers all queries as one batch job, "
         "so ms_per_query = batch time / queries.")


def experiment_scaling(d):
    train, _, targets = d.split(0)
    users = targets["paper"]
    visible, _ = d.holdout(users, "paper")
    tok = d.tokens(d.inter[d.is_eligible[d.inter["u"]]], TOKENS)
    qtok = d.tokens(visible, TOKENS)
    rows = []

    def run(study, cores, fraction):
        spark = spark_lsh.start(cores)
        keep = train if fraction == 1 else np.random.default_rng(SEED).choice(train, round(fraction * len(train)), replace=False)
        m = np.isin(tok[0], keep)
        full, s_min = timed(spark_lsh.signatures, tok[0][m], tok[1][m], SIGNATURE, "scale_full")
        query, s_q = timed(spark_lsh.signatures, *qtok, SIGNATURE, "scale_query")
        (_,), info = neighbour_lists(keep, full, [query], CANDIDATES)
        assert spark.sparkContext.defaultParallelism == cores
        rows.append({"study": study, "cores": cores, "indexed_shoppers": len(keep), "token_rows": int(m.sum()),
                     "minhash_s": s_min, "query_minhash_s": s_q, "index_s": info["build_s"], "search_s": info["lookup_s"],
                     "total_s": s_min + s_q + info["build_s"] + info["lookup_s"],
                     "candidates_per_query": info["candidates_per_query"], "spark_GB": spark_lsh.jvm_gb()})
        print(rows[-1])

    for cores in SCALING_CORES:
        run("cores", cores, 1.0)
    for fraction in SCALING_FRACTIONS:
        run("data size", SPARK_CORES, fraction)
    spark_lsh.start(SPARK_CORES)
    df = pd.DataFrame(rows)
    one_core = df.loc[(df["study"] == "cores") & (df["cores"] == 1), "total_s"].iloc[0]
    df["speed_up"] = np.where(df["study"] == "cores", one_core / df["total_s"], np.nan)
    save(df, "scaling_study", "Spark LSH scaling: cores and data size",
         f"Paper target, {len(users):,} query shoppers, signature {SIGNATURE}, top {CANDIDATES} reranked. "
         "total_s = MinHash (indexed + query shoppers) + index build + neighbour search. "
         "cores: all shoppers on local[1..8]; data size: a random 25/50/100% of the indexed shoppers on "
         f"local[{SPARK_CORES}].")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    names = [a for a in sys.argv[1:] if a in EXPERIMENTS] or EXPERIMENTS
    spark_lsh.clean()
    spark_lsh.start()
    d = Data()
    for name in names:
        t0 = time.time()
        print(f"\n===== {name} =====")
        {"signature": experiment_signature, "bands": experiment_bands, "actions": experiment_actions,
         "main": experiment_main, "timing": experiment_timing, "scaling": experiment_scaling}[name](d)
        print(f"{name} done in {(time.time() - t0) / 60:.1f} min, peak memory {peak_gb():.1f} GB (Python)")
    with open(os.path.join(OUT_DIR, "config.json"), "w", encoding="utf-8") as f:
        json.dump({k: v for k, v in vars(config).items() if k.isupper() and isinstance(v, (int, float, str, list, dict))},
                  f, indent=2, default=str)
    spark_lsh.stop()
    spark_lsh.clean()


if __name__ == "__main__":
    main()
