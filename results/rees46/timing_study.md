# Time and memory of every step (LSH Forest + KG, method B)

Split 0, paper target: 398,842 indexed shoppers, 3,000 query shoppers, signature 200, tokens 'paper', forest returns 50, best 10 kept, β = 3, top 20. One laptop (Apple M1, 8 GB), one Python process.
memory_after_GB = memory of the Python process right after the step; step_peak_GB = highest memory during the step (sampled every 20 ms; for the two loading steps: the process peak so far). The 3 'per query' rows share one loop, so they share one peak.

| step | seconds | ms_per_shopper | memory_after_GB | step_peak_GB |
|---|---|---|---|---|
| load interactions (DuckDB) | 5.120 | nan | 0.379 | 1.978 |
| load KG catalog (Neo4j) | 2.423 | nan | 0.379 | 1.978 |
| KG behaviour facts (popularity, COMPLEMENTS) | 1.927 | nan | 1.717 | 1.792 |
| score matrix (shopper x product) | 0.287 | nan | 1.634 | 1.634 |
| hide the test products | 0.161 | nan | 1.636 | 1.636 |
| token sets of all indexed shoppers | 0.055 | nan | 1.668 | 1.668 |
| MinHash, all indexed shoppers | 15.831 | 0.038 | 0.563 | 1.934 |
| MinHash, query shoppers | 0.072 | 0.024 | 0.737 | 0.737 |
| LSH Forest build (train shoppers) | 8.899 | 0.022 | 0.889 | 1.472 |
| neighbour search (forest returns 50, best 10 kept) | 4.946 | 1.649 | 1.522 | 1.631 |
| per query: LSH score from the neighbours | 0.337 | 0.112 | 0.755 | 1.698 |
| per query: KG score | 1.181 | 0.394 | 0.755 | 1.698 |
| per query: combine (β = 3) + rank top 20 | 0.749 | 0.250 | 0.755 | 1.698 |
| TOTAL per query shopper (MinHash + search + scoring + ranking) | 7.284 | 2.428 | nan | nan |
