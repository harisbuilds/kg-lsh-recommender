# Spark LSH scaling: cores and data size

Paper target, 3,000 query shoppers, signature 200, top 50 reranked. total_s = MinHash (indexed + query shoppers) + index build + neighbour search. cores: all shoppers on local[1..8]; data size: a random 25/50/100% of the indexed shoppers on local[8].

| study | cores | indexed_shoppers | token_rows | minhash_s | query_minhash_s | index_s | search_s | total_s | candidates_per_query | spark_GB | speed_up |
|---|---|---|---|---|---|---|---|---|---|---|---|
| cores | 1 | 398842 | 8841441 | 32.381 | 0.555 | 90.579 | 25.579 | 149.094 | 1273.824 | 1.158 | 1.000 |
| cores | 2 | 398842 | 8841441 | 18.464 | 0.519 | 59.197 | 18.055 | 96.236 | 1273.824 | 0.869 | 1.549 |
| cores | 4 | 398842 | 8841441 | 19.494 | 0.713 | 57.645 | 13.910 | 91.762 | 1273.824 | 0.729 | 1.625 |
| cores | 8 | 398842 | 8841441 | 23.482 | 0.715 | 49.040 | 18.165 | 91.402 | 1273.824 | 0.833 | 1.631 |
| data size | 8 | 99710 | 2212010 | 12.086 | 0.600 | 12.866 | 7.549 | 33.102 | 767.602 | 1.151 | nan |
| data size | 8 | 199421 | 4425340 | 7.926 | 0.459 | 22.979 | 9.106 | 40.470 | 1003.412 | 1.406 | nan |
| data size | 8 | 398842 | 8841441 | 15.069 | 0.500 | 41.500 | 13.678 | 70.747 | 1273.824 | 0.649 | nan |
