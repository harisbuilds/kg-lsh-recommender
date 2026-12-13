import os
import shutil
import subprocess
import sys
import time
import warnings

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from config import (ROOT, SPARK_BAND_ROWS, SPARK_BATCH, SPARK_CORES, SPARK_DRIVER_MEMORY, SPARK_MAX_BUCKET,
                    SPARK_PARTITIONS, SPARK_WORK_DIR)

HERE = os.path.dirname(os.path.abspath(__file__))

_spark = None


def start(cores=None):
    global _spark
    if _spark is not None and cores in (None, _spark.sparkContext.defaultParallelism):
        return _spark
    cores = cores or SPARK_CORES
    stop()
    if "JAVA_HOME" not in os.environ:
        for path in ("/opt/homebrew/opt/openjdk@21", "/opt/homebrew/opt/openjdk@17",
                     "/usr/local/opt/openjdk@21", "/usr/local/opt/openjdk@17"):
            if os.path.exists(path):
                os.environ["JAVA_HOME"] = path
                break
    os.environ["PYSPARK_PYTHON"] = os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable
    warnings.filterwarnings("ignore", message=".*pandas >= 3.0.0.*")
    warnings.filterwarnings("ignore", message=".*copy keyword is deprecated.*")
    os.makedirs(os.path.join(SPARK_WORK_DIR, "tmp"), exist_ok=True)
    os.environ["SPARK_LOCAL_IP"] = "127.0.0.1"

    from pyspark.sql import SparkSession
    _spark = (SparkSession.builder.master(f"local[{cores}]").appName("kg-lsh-spark")
              .config("spark.driver.memory", SPARK_DRIVER_MEMORY)
              .config("spark.sql.shuffle.partitions", str(SPARK_PARTITIONS))
              .config("spark.local.dir", os.path.join(SPARK_WORK_DIR, "tmp"))
              .config("spark.driver.host", "127.0.0.1")
              .config("spark.driver.bindAddress", "127.0.0.1")
              .config("spark.sql.execution.arrow.pyspark.enabled", "true")
              .config("spark.sql.execution.arrow.maxRecordsPerBatch", str(SPARK_BATCH))
              .config("spark.ui.showConsoleProgress", "false")
              .getOrCreate())
    _spark.sparkContext.setLogLevel("ERROR")
    _spark.sparkContext.addPyFile(os.path.join(ROOT, "config.py"))
    _spark.sparkContext.addPyFile(os.path.join(HERE, "lsh.py"))
    print(f"Spark {_spark.version} on local[{cores}] - UI {_spark.sparkContext.uiWebUrl}")
    return _spark


def stop():
    global _spark
    if _spark is not None:
        _spark.stop()
        _spark = None


def jvm_gb():
    try:
        pid = _spark.sparkContext._gateway.proc.pid
        out = subprocess.run(["ps", "-o", "rss=", "-p", str(pid)], capture_output=True, text=True).stdout
        return int(out.strip()) * 1024 / 1e9
    except Exception:
        return float("nan")


def disk_mb(path):
    return sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(path) for f in fs) / 1e6


def clean():
    _last_index.clear()
    shutil.rmtree(SPARK_WORK_DIR, ignore_errors=True)


class Signatures:
    def __init__(self, path, length, stamp=None):
        self.path, self.length = path, length
        self.stamp = stamp if stamp is not None else time.time()

    def df(self):
        from pyspark.sql import functions as F
        return start().read.parquet(self.path).select("u", F.slice("sig", 1, self.length).alias("sig"))

    def prefix(self, length):
        return Signatures(self.path, length, self.stamp)

    def users(self):
        return pq.read_table(self.path, columns=["u"]).column("u").to_numpy()

    def head(self, n):
        t = pq.read_table(self.path).slice(0, n).to_pandas()
        return t["u"].to_numpy(), np.stack(t["sig"].to_numpy())[:, :self.length]

    def to_numpy(self):
        t = pq.read_table(self.path).to_pandas().sort_values("u")
        return t["u"].to_numpy(), np.stack(t["sig"].to_numpy())[:, :self.length].astype(np.uint32)


def _sign(length):
    def sign(chunks):
        import lsh
        for pdf in chunks:
            if len(pdf) == 0:
                continue
            lens = pdf["hashes"].map(len).to_numpy()
            users = np.repeat(pdf["u"].to_numpy(), lens)
            hashes = np.concatenate(pdf["hashes"].to_list()).astype(np.uint64)
            keys, sig = lsh.minhash(users, hashes, length, users_per_chunk=500)
            yield pd.DataFrame({"u": keys, "sig": list(sig.astype(np.int64))})
    return sign


def signatures(users, hashes, length, name):
    from pyspark.sql import functions as F
    spark = start()
    tokens_path = os.path.join(SPARK_WORK_DIR, f"{name}_tokens")
    sigs_path = os.path.join(SPARK_WORK_DIR, f"{name}_sigs")
    shutil.rmtree(tokens_path, ignore_errors=True)
    os.makedirs(tokens_path)
    pq.write_table(pa.table({"u": np.asarray(users, np.int64), "h": np.asarray(hashes).astype(np.int64)}),
                   os.path.join(tokens_path, "part-0.parquet"), row_group_size=500_000)

    sets = spark.read.parquet(tokens_path).groupBy("u").agg(F.collect_list("h").alias("hashes"))
    sets.mapInPandas(_sign(length), "u long, sig array<long>").write.mode("overwrite").parquet(sigs_path)
    shutil.rmtree(tokens_path, ignore_errors=True)
    return Signatures(sigs_path, length)


def bands(sigs_df, length, rows):
    from pyspark.sql import functions as F
    pieces = [F.xxhash64(F.slice("sig", b * rows + 1, rows)) for b in range(length // rows)]
    return sigs_df.select("u", F.posexplode(F.array(*pieces)).alias("band", "bucket"))


_last_index = {}


def build_index(full, train, rows=SPARK_BAND_ROWS, max_bucket=SPARK_MAX_BUCKET):
    from pyspark.sql import Window
    from pyspark.sql import functions as F
    train = np.asarray(train, np.int64)
    key = (full.path, full.stamp, full.length, rows, max_bucket, hash(train.tobytes()))
    if _last_index.get("key") == key:
        return _last_index["path"], _last_index["build_s"]
    t = time.time()
    spark = start()
    train_df = spark.createDataFrame(pd.DataFrame({"u": train}))
    idx = bands(full.df().join(F.broadcast(train_df), "u"), full.length, rows)
    size = F.count("*").over(Window.partitionBy("band", "bucket"))
    path = os.path.join(SPARK_WORK_DIR, "index")
    (idx.withColumn("size", size).filter(F.col("size") <= max_bucket).drop("size")
        .withColumnRenamed("u", "nb").write.mode("overwrite").parquet(path))
    _last_index.update(key=key, path=path, build_s=time.time() - t)
    return path, _last_index["build_s"]


def query_index(index_path, full, queries, candidates, n, rows=SPARK_BAND_ROWS):
    from pyspark.sql import Window
    from pyspark.sql import functions as F
    spark = start()
    index = spark.read.parquet(index_path)
    q = None
    for i, sigs in enumerate(queries):
        part = bands(sigs.df(), sigs.length, rows).withColumn("qset", F.lit(i))
        q = part if q is None else q.unionByName(part)
    q = q.withColumnRenamed("u", "query")

    per_query = Window.partitionBy("qset", "query")
    tie = F.xxhash64("query", "nb")
    cand = (q.join(index, ["band", "bucket"])
             .groupBy("qset", "query", "nb").agg(F.count("*").alias("shared"))
             .withColumn("n_cand", F.count("*").over(per_query))
             .withColumn("rank", F.row_number().over(per_query.orderBy(F.desc("shared"), tie)))
             .filter(F.col("rank") <= candidates))

    if candidates > n:
        qsig = None
        for i, sigs in enumerate(queries):
            part = sigs.df().select(F.lit(i).alias("qset"), F.col("u").alias("query"), F.col("sig").alias("qsig"))
            qsig = part if qsig is None else qsig.unionByName(part)
        tsig = full.df().select(F.col("u").alias("nb"), F.col("sig").alias("tsig"))
        agree = F.expr("aggregate(zip_with(qsig, tsig, (a, b) -> int(a = b)), 0, (s, x) -> s + x)")
        cand = (cand.join(qsig, ["qset", "query"]).join(tsig, "nb")
                    .withColumn("agree", agree)
                    .withColumn("rank", F.row_number().over(per_query.orderBy(F.desc("agree"), F.desc("shared"), tie)))
                    .filter(F.col("rank") <= n))
    return cand.select("qset", "query", "nb", "rank", "n_cand").toPandas()


def neighbour_lists(train, full, queries, candidates, n=10, rows=SPARK_BAND_ROWS, max_bucket=SPARK_MAX_BUCKET):
    index_path, build_s = build_index(full, train, rows, max_bucket)
    t = time.time()
    res = query_index(index_path, full, queries, candidates, n, rows)
    lookup_s = time.time() - t

    res = res.sort_values(["qset", "query", "rank"])
    out, n_queries, found = [], 0, 0
    for i, sigs in enumerate(queries):
        sub = res[res["qset"] == i]
        lists = {u: g["nb"].tolist() for u, g in sub.groupby("query")}
        users = sigs.users()
        out.append({int(u): lists.get(u, []) for u in users})
        n_queries += len(users)
        found += len(lists)
    per_query = res.drop_duplicates(["qset", "query"])
    info = {"build_s": build_s, "lookup_ms": 1000 * lookup_s / n_queries, "lookup_s": lookup_s,
            "index_mb": disk_mb(index_path), "candidates_per_query": per_query["n_cand"].sum() / n_queries,
            "queries_with_neighbours": found / n_queries}
    return out, info
