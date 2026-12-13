import json
import os
import resource
import sys
import time

import duckdb
import numpy as np
import pandas as pd

import config
from config import (BETA, BETAS, CANDIDATES, DATASET, EVENT_NAMES, EVENT_TOKENS, EVENTS, EXACT_NEIGHBOUR_USERS,
                    EXAMPLES_PER_TARGET, INTENT_FROM, K, LIGHT_MAX, LIGHT_MIN, LIST_LEN, LSH_TREES, MAX_ITEMS,
                    MAX_TEST_USERS, MIN_ITEMS, NEIGHBOURS, OUT_DIR, PAPER_TOKENS, PAPER_WEIGHTING, RANK_K,
                    RECENT_FIRST, REPETITIONS, SAMPLE, SEED, SIGNATURE, SIGNATURE_LENGTHS, TEST_FRACTION,
                    TOKEN_SCHEMES, TOKENS, WEIGHTING, WEIGHTINGS)
from utils import lsh
from utils.kg import KG

EXPERIMENTS = ["signature", "actions", "main", "timing"]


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
        self.load_s = time.time() - t0
        t_kg = time.time()
        self.kg = KG(self.items)
        self.kg_s = time.time() - t_kg

        self.scores = {}
        rng = np.random.default_rng(SEED)
        n_test = round(TEST_FRACTION * len(self.eligible))
        self.val = (rng.choice(self.eligible, n_test, replace=False), rng.choice(self.light, MAX_TEST_USERS, replace=False))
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

    def signatures(self, rows, scheme, with_kg, length):
        return lsh.minhash(*self.tokens(rows, scheme, with_kg), length)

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


def neighbour_lists(train, full, queries, candidates=NEIGHBOURS):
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
    info = {"build_s": build_s, "lookup_ms": 1000 * np.mean(lookup),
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


def experiment_signature(d):
    train, test_all, targets = d.split(0)
    d.kg.fit_behaviour(d.inter[~np.isin(d.inter["u"], test_all)])
    users = targets["paper"]
    visible, hidden = d.holdout(users, "paper")
    full = d.signatures(d.inter[d.is_eligible[d.inter["u"]]], "paper", False, max(SIGNATURE_LENGTHS))
    query = d.signatures(visible, "paper", False, max(SIGNATURE_LENGTHS))
    exact = exact_neighbours(d, train, visible, users[:EXACT_NEIGHBOUR_USERS])
    scores = d.score_matrix(PAPER_WEIGHTING)
    seen = visible.groupby("u")["item"].apply(np.unique).to_dict()

    rows = []
    for length, candidates in [(n, c) for n in SIGNATURE_LENGTHS for c in (NEIGHBOURS, CANDIDATES)]:
        (nbs,), info = neighbour_lists(train, (full[0], full[1][:, :length]), [(query[0], query[1][:, :length])], candidates)
        sc = Scorer(d.kg)
        for u in users:
            sc.add("lsh", lsh.top_k(lsh.neighbour_scores(scores, nbs[u]), seen[u], K), hidden[u])
        found = [len(set(nbs[u]) & set(sorted(exact[u][0], key=exact[u][0].get, reverse=True)[:NEIGHBOURS])) / NEIGHBOURS
                 for u in exact]
        jac_found = [np.mean([exact[u][0].get(n, 0.0) for n in nbs[u]]) for u in exact]
        m = sc.table(d.n_items).iloc[0]
        rows.append({"signature": length, "forest_returns": candidates, "index_MB": info["index_mb"], "build_s": info["build_s"],
                     "lookup_ms": info["lookup_ms"], "neighbour_recall@10": np.mean(found),
                     "jaccard_found": np.mean(jac_found), "jaccard_exact": np.mean([exact[u][1] for u in exact]),
                     "AP@5": m["AP@5"], "P@5": m["P@5"], "Recall@5": m["Recall@5"], "peak_GB": peak_gb()})
        print(rows[-1])
    save(pd.DataFrame(rows), "signature_study", "Signature length (paper method)",
         f"{len(train):,} indexed shoppers, {len(users):,} test shoppers (paper target), "
         f"exact neighbours for {len(exact)} of them. index_MB = hash data stored in the forest.\n"
         f"forest_returns = {NEIGHBOURS}: the paper (forest answer used as is); {CANDIDATES}: the forest returns "
         f"{CANDIDATES} candidates and the {NEIGHBOURS} with the most agreeing signature values are kept.")


def experiment_actions(d):
    train, test_all, targets = d.split(0)
    d.kg.fit_behaviour(d.inter[~np.isin(d.inter["u"], test_all)])
    holdouts = {t: d.holdout(targets[t], t) for t in ("paper", "intent")}
    rows = []
    for scheme in TOKEN_SCHEMES:
        full = d.signatures(d.inter[d.is_eligible[d.inter["u"]]], scheme, False, SIGNATURE)
        queries = {t: d.signatures(v, scheme, False, SIGNATURE) for t, (v, _) in holdouts.items()}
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
    nbs, lookups, done = {}, {}, {}
    for name, setup in CONFIGS.items():
        if setup not in done:
            queries = [d.signatures(v, *setup[:2], SIGNATURE) for v, _ in holdouts.values()]
            done[setup] = neighbour_lists(train, full[setup[:2]], queries, setup[2])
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
                examples.append((target, u, g, hidden[u], recs))
        t = sc.table(d.n_items)
        t.insert(0, "target", target)
        tables.append(t)
    out = pd.concat(tables)
    out.insert(0, "rep", rep)
    return out, examples


def experiment_main(d):
    eligible_rows = d.inter[d.is_eligible[d.inter["u"]]]
    full = {c[:2]: d.signatures(eligible_rows, *c[:2], SIGNATURE) for c in set(CONFIGS.values())}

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
    save(summary, "main_results", "All methods (mean of repetitions)",
         f"{REPETITIONS} repetitions, up to {MAX_TEST_USERS:,} test shoppers per target, signature {SIGNATURE}, "
         f"tokens '{TOKENS}', weights '{WEIGHTING}'. β for B and A+B chosen on separate validation shoppers. "
         "scoring_ms = LSH lookup + scoring + ranking per shopper (MinHash of the query not included).\n"
         f"AP@5, P@5, Recall@5, coverage and long_tail use the top {K}; Recall@k and NDCG@k the top k of the "
         f"same ranked list (k = {RANK_K}).")
    write_examples(d, examples, best)


class MemoryWatch:
    def __init__(self):
        import threading
        import psutil
        self.proc, self.peak, self.running = psutil.Process(), 0, True
        self.thread = threading.Thread(target=self.watch, daemon=True)
        self.thread.start()

    def watch(self):
        while self.running:
            self.peak = max(self.peak, self.proc.memory_info().rss)
            time.sleep(0.02)

    def now_gb(self):
        return self.proc.memory_info().rss / 1e9

    def reset(self):
        self.peak = self.proc.memory_info().rss

    def stop(self):
        self.running = False
        self.thread.join()


def experiment_timing(d):
    beta = BETA
    mem, stages = MemoryWatch(), []

    def record(name, seconds, shoppers=None, peak=None):
        stages.append({"step": name, "seconds": seconds,
                       "ms_per_shopper": 1000 * seconds / shoppers if shoppers else np.nan,
                       "memory_after_GB": mem.now_gb(),
                       "step_peak_GB": max(peak or mem.peak, mem.now_gb() * 1e9) / 1e9})
        print(stages[-1], flush=True)

    def step(name, fn, *args, shoppers=None):
        mem.reset()
        out, seconds = timed(fn, *args)
        record(name, seconds, shoppers)
        return out

    record("load interactions (DuckDB)", d.load_s, peak=peak_gb() * 1e9)
    record("load KG catalog (Neo4j)", d.kg_s, peak=peak_gb() * 1e9)
    train, test_all, targets = d.split(0)
    users = targets["paper"]
    step("KG behaviour facts (popularity, COMPLEMENTS)", d.kg.fit_behaviour, d.inter[~np.isin(d.inter["u"], test_all)])
    d.scores.pop(WEIGHTING, None)
    scores = step("score matrix (shopper x product)", d.score_matrix, WEIGHTING)
    visible, hidden = step("hide the test products", d.holdout, users, "paper")
    eligible = d.inter[d.is_eligible[d.inter["u"]]]
    tok = step("token sets of all indexed shoppers", d.tokens, eligible, TOKENS)
    n_all = len(np.unique(tok[0]))
    keys, sigs = step("MinHash, all indexed shoppers", lsh.minhash, *tok, SIGNATURE, shoppers=n_all)
    del tok
    qkeys, qsigs = step("MinHash, query shoppers", lambda: lsh.minhash(*d.tokens(visible, TOKENS), SIGNATURE),
                        shoppers=len(users))
    pos = np.searchsorted(keys, train)
    forest = step("LSH Forest build (train shoppers)", lsh.build_forest, keys[pos], sigs[pos], shoppers=len(train))

    def search():
        out = {}
        for u, s_ in zip(qkeys, qsigs):
            nb = lsh.neighbours(forest, s_, CANDIDATES)
            out[u] = lsh.rerank(nb, s_, sigs[np.searchsorted(keys, nb)], NEIGHBOURS)
        return out
    nbs = step(f"neighbour search (forest returns {CANDIDATES}, best {NEIGHBOURS} kept)", search, shoppers=len(users))

    groups = dict(tuple(visible.groupby("u")))
    t_lsh = t_kg = t_rank = 0.0
    mem.reset()
    for u in users:
        g = groups[u]
        w = lsh.action_weights(g["event"].to_numpy(), g["count"].to_numpy(), *WEIGHTINGS[WEIGHTING])
        seen = np.unique(g["item"].to_numpy())
        a, s1 = timed(lsh.neighbour_scores, scores, nbs[u])
        b, s2 = timed(d.kg.scores, g["item"].to_numpy(), w)
        _, s3 = timed(lambda: lsh.top_k(normalise(a) + beta * normalise(b), seen, LIST_LEN))
        t_lsh, t_kg, t_rank = t_lsh + s1, t_kg + s2, t_rank + s3
    peak = mem.peak
    record("per query: LSH score from the neighbours", t_lsh, len(users), peak)
    record("per query: KG score", t_kg, len(users), peak)
    record(f"per query: combine (β = {beta}) + rank top {LIST_LEN}", t_rank, len(users), peak)
    mem.stop()

    df = pd.DataFrame(stages)
    per_query = df["step"].str.startswith(("MinHash, query", "neighbour search", "per query"))
    total = {"step": "TOTAL per query shopper (MinHash + search + scoring + ranking)",
             "seconds": df.loc[per_query, "seconds"].sum(), "ms_per_shopper": df.loc[per_query, "ms_per_shopper"].sum(),
             "memory_after_GB": np.nan, "step_peak_GB": np.nan}
    df = pd.concat([df, pd.DataFrame([total])], ignore_index=True)
    save(df, "timing_study", "Time and memory of every step (LSH Forest + KG, method B)",
         f"Split 0, paper target: {len(train):,} indexed shoppers, {len(users):,} query shoppers, signature {SIGNATURE}, "
         f"tokens '{TOKENS}', forest returns {CANDIDATES}, best {NEIGHBOURS} kept, β = {beta}, top {LIST_LEN}. "
         f"One laptop (Apple M1, 8 GB), one Python process.\n"
         "memory_after_GB = memory of the Python process right after the step; step_peak_GB = highest memory "
         "during the step (sampled every 20 ms; for the two loading steps: the process peak so far). "
         "The 3 'per query' rows share one loop, so they share one peak.")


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
    for target, u, g, hidden, recs in examples:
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


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    d = Data()
    for name in sys.argv[1:] or EXPERIMENTS:
        t0 = time.time()
        print(f"\n===== {name} =====")
        {"signature": experiment_signature, "actions": experiment_actions, "main": experiment_main,
         "timing": experiment_timing}[name](d)
        print(f"{name} done in {(time.time() - t0) / 60:.1f} min, peak memory {peak_gb():.1f} GB")
    with open(os.path.join(OUT_DIR, "config.json"), "w", encoding="utf-8") as f:
        json.dump({k: v for k, v in vars(config).items() if k.isupper() and isinstance(v, (int, float, str, list, dict))},
                  f, indent=2, default=str)


if __name__ == "__main__":
    main()
