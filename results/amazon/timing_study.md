# Time and memory of every step (LSH Forest + KG, method B)

Split 0, paper target: 370,096 indexed shoppers, 3,000 query shoppers, signature 200, tokens 'paper', forest returns 50, best 10 kept, β = 1, top 20. One laptop (Apple M1, 8 GB), one Python process.
memory_after_GB = memory of the Python process right after the step; step_peak_GB = highest memory during the step (sampled every 20 ms; for the two loading steps: the process peak so far). The 3 'per query' rows share one loop, so they share one peak.

| step | seconds | ms_per_shopper | memory_after_GB | step_peak_GB |
|---|---|---|---|---|
| load interactions (DuckDB) | 5.225 | nan | 0.387 | 1.763 |
| load KG catalog (Neo4j) | 16.929 | nan | 0.387 | 1.763 |
| KG behaviour facts (popularity, COMPLEMENTS) | 12.637 | nan | 0.722 | 1.591 |
| score matrix (shopper x product) | 0.138 | nan | 0.762 | 0.762 |
| hide the test products | 0.162 | nan | 0.968 | 0.968 |
| token sets of all indexed shoppers | 0.087 | nan | 1.393 | 1.393 |
| MinHash, all indexed shoppers | 10.304 | 0.026 | 0.745 | 1.593 |
| MinHash, query shoppers | 0.072 | 0.024 | 0.815 | 0.856 |
| LSH Forest build (train shoppers) | 8.233 | 0.022 | 0.786 | 1.208 |
| neighbour search (forest returns 50, best 10 kept) | 4.973 | 1.658 | 1.042 | 1.476 |
| per query: LSH score from the neighbours | 1.858 | 0.619 | 0.317 | 1.314 |
| per query: KG score | 50.240 | 16.747 | 0.318 | 1.314 |
| per query: combine (β = 1) + rank top 20 | 12.959 | 4.320 | 0.318 | 1.314 |
| TOTAL per query shopper (MinHash + search + scoring + ranking) | 70.102 | 23.367 | nan | nan |
