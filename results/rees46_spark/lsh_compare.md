# Spark LSH vs the original numpy + datasketch LSH

Same split, same 3,000 query shoppers, same signatures (Spark == numpy on 5,000 checked: True), top 50 candidates reranked to 10, weights 'log count x 1/4/8'. neighbour_recall@10 / jaccard against exact Jaccard neighbours of 200 shoppers.
The forest answers one query at a time in memory; Spark answers all queries as one batch job, so ms_per_query = batch time / queries.

| LSH | minhash_all_s | index_build_s | search_all_queries_s | ms_per_query | neighbour_recall@10 | jaccard_found | jaccard_exact | AP@5 | P@5 | Recall@5 |
|---|---|---|---|---|---|---|---|---|---|---|
| numpy + datasketch LSH Forest (original) | 16.535 | 7.992 | 4.141 | 1.380 | 13.40% | 0.136 | 0.192 | 7.13% | 11.61% | 11.61% |
| Spark banded LSH (this copy) | 18.893 | 41.156 | 13.347 | 4.449 | 41.15% | 0.173 | 0.192 | 8.93% | 14.38% | 14.38% |
