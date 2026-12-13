import os

ROOT = os.path.dirname(os.path.abspath(__file__))


def _load_env(path):
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            name, sep, value = line.strip().partition("=")
            if sep and not name.startswith("#"):
                os.environ.setdefault(name.strip(), value.strip().strip("'\""))


_load_env(os.path.join(ROOT, ".env"))

DATASET_DIR = os.path.join(ROOT, "dataset")
RESULTS_DIR = os.path.join(ROOT, "results")

REES46_DIR = os.path.join(DATASET_DIR, "rees46")
REES46_CSV = os.path.join(REES46_DIR, "2019-Oct.csv")
REES46_EVENTS = os.path.join(REES46_DIR, "events_oct.parquet")

ENRICHED_DIR = os.path.join(DATASET_DIR, "enriched")
ENRICHED_EVENTS = os.path.join(ENRICHED_DIR, "events_oct_enriched.parquet")

AMAZON_DIR = os.path.join(DATASET_DIR, "amazon")
AMAZON_RAW_DIR = os.path.join(AMAZON_DIR, "raw")
AMAZON_EVENTS = os.path.join(AMAZON_DIR, "interactions.parquet")

KG_DIRS = {"rees46": os.path.join(REES46_DIR, "kg"), "enriched": os.path.join(ENRICHED_DIR, "kg"),
           "amazon": os.path.join(AMAZON_DIR, "kg")}
NEO4J_DATABASES = {"rees46": "neo4j", "enriched": "enriched", "amazon": "amazon"}
SPARK_WORK_DIR = os.path.join(DATASET_DIR, "spark_work")

DATASET = os.environ.get("DATASET", "rees46")
SAMPLE = float(os.environ.get("SAMPLE", 1))
PARENT_CREDIT = [float(x) for x in os.environ.get("PARENT_CREDIT", "").split(",") if x.strip()]

EVENTS = {"rees46": REES46_EVENTS, "enriched": ENRICHED_EVENTS, "amazon": AMAZON_EVENTS}[DATASET]
KG_DIR = KG_DIRS[DATASET]
NEO4J_DATABASE = NEO4J_DATABASES[DATASET]
_SUFFIX = (f"_sample{round(100 * SAMPLE)}" if SAMPLE < 1 else "") + ("_parent" if PARENT_CREDIT else "")
OUT_DIR = os.path.join(RESULTS_DIR, DATASET + _SUFFIX)
SPARK_OUT_DIR = os.path.join(RESULTS_DIR, f"{DATASET}_spark{_SUFFIX}")

MONTH_START, MONTH_END = "2019-10-01", "2019-11-01"
DUCKDB_MEMORY_LIMIT = "3GB"
REES46_COLUMNS = {
    "event_time": "VARCHAR", "event_type": "VARCHAR", "product_id": "BIGINT",
    "category_id": "VARCHAR", "category_code": "VARCHAR", "brand": "VARCHAR",
    "price": "DOUBLE", "user_id": "BIGINT", "user_session": "VARCHAR",
}
AMAZON_BASE_URL = "https://mcauleylab.ucsd.edu/public_datasets/data/amazon_2023"
AMAZON_CATEGORIES = ["Cell_Phones_and_Accessories", "Video_Games", "Sports_and_Outdoors",
                     "Beauty_and_Personal_Care"]

COMPLEMENT_MIN_SHOPPERS = 20
COMPLEMENT_MIN_LIFT = 2.0
COMPLEMENT_MAX_CATEGORIES = 50
BASKET_GAP_DAYS = 30
KG_SAVE_CSV = True

NEO4J_URI = "neo4j://127.0.0.1:7687"
NEO4J_USER = "neo4j"
NEO4J_BATCH_SIZE = 10_000
NEO4J_CLEAR_FIRST = True
NEO4J_LOAD_SHOPPERS = DATASET == "rees46"

LLM_BASE_URL = os.environ.get("LLM_BASE_URL") or "https://api.openai.com/v1"
LLM_MODEL = os.environ.get("LLM_MODEL") or "gpt-5-mini"
LLM_PROMPT_VERSION = "v2"
LLM_PARALLEL = 4
LLM_TRIES = 5
LLM_TOP_BRANDS = 12
LLM_TOP_ALSO_VIEWED = 6
LLM_MIN_CONFIDENCE = 0.5

MINHASH_SEED = 1
LSH_TREES = 8
SPARK_CORES = 8
SPARK_DRIVER_MEMORY = os.environ.get("SPARK_DRIVER_MEMORY", "3g")
SPARK_PARTITIONS = int(os.environ.get("SPARK_PARTITIONS", 64))
SPARK_BAND_ROWS = 2
SPARK_MAX_BUCKET = 300
SPARK_BATCH = 2000

EVENT_NAMES = ["viewed", "carted", "bought"]
EVENT_TOKENS = ["V", "C", "B"]
INTENT_FROM = 1
RECENT_FIRST = False

SIGNATURE_LENGTHS = [50, 100, 150, 200, 250]
SIGNATURE = 200
TOKEN_SCHEMES = ["paper", "item", "item+intent"]
WEIGHTINGS = {
    "paper (count x 1/4/8)": ((1, 4, 8), "count"),
    "log count x 1/4/8": ((1, 4, 8), "log"),
    "once x 1/4/8": ((1, 4, 8), "once"),
    "once x 1/10/20": ((1, 10, 20), "once"),
}
PAPER_TOKENS, PAPER_WEIGHTING = "paper", "paper (count x 1/4/8)"
TOKENS = "paper"
WEIGHTING = "log count x 1/4/8"
MIN_ITEMS, MAX_ITEMS = 10, 99
LIGHT_MIN, LIGHT_MAX = 3, 9

if DATASET == "amazon":
    EVENT_NAMES = ["rated 1-2★", "rated 3★", "rated 4★", "rated 5★"]
    EVENT_TOKENS = ["D", "N", "L", "L"]
    INTENT_FROM = 2
    RECENT_FIRST = True
    LIGHT_MIN = 5
    WEIGHTINGS = {
        "every rating = a buy (paper)": ((1, 1, 1, 1), "once"),
        "stars 0 / 0.25 / 0.75 / 1": ((0, 0.25, 0.75, 1), "once"),
        "stars 1 / 2 / 3 / 4": ((1, 2, 3, 4), "once"),
    }
    PAPER_TOKENS, PAPER_WEIGHTING = "item", "every rating = a buy (paper)"
    TOKENS = os.environ.get("TOKENS", "paper")
    WEIGHTING = os.environ.get("WEIGHTING", "stars 1 / 2 / 3 / 4")

TEST_FRACTION = 0.05
MAX_TEST_USERS = 3000
REPETITIONS = 5
K = 5
NEIGHBOURS = 2 * K
LIST_LEN = 20
RANK_K = [5, 10, 20]
CANDIDATES = 50
BETAS = [0.1, 0.3, 1, 3, 10]
EXACT_NEIGHBOUR_USERS = 200
EXAMPLES_PER_TARGET = 5
SEED = 42

BETA = float(os.environ.get("BETA", 1 if DATASET == "amazon" else 3))
BETA = int(BETA) if BETA.is_integer() else BETA

BAND_SETTINGS = [(2, 300), (2, 1000), (3, 300), (3, 1000), (4, 1000)]
SCALING_CORES = [1, 2, 4, 8]
SCALING_FRACTIONS = [0.25, 0.5, 1.0]

COLD_START_NEW_FRACTION = 0.10
COLD_START_TOP = 10
COLD_START_SEED = 7

ANALYSIS_REP = 0
