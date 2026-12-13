# Signature length (paper method, LSH on Spark)

398,842 indexed shoppers, 3,000 test shoppers (paper target), exact neighbours for 200 of them. Bands of 2 values, buckets with more than 300 shoppers skipped. index_MB = band index on disk (parquet).
ranked_by 'shared bands': the 10 candidates sharing the most bands (LSH answer as is, like the paper's forest answer); 'top 50 reranked': the 50 best by shared bands, then the 10 with the most agreeing signature values are kept.
lookup_ms = Spark time for the whole batch of queries / number of queries. peak_GB = Python process, spark_GB = Spark's Java process.

| signature | bands | ranked_by | candidates_per_query | index_MB | build_s | lookup_ms | neighbour_recall@10 | jaccard_found | jaccard_exact | AP@5 | P@5 | Recall@5 | peak_GB | spark_GB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 50 | 25 | shared bands | 371.661 | 93.332 | 16.272 | 1.731 | 10.50% | 0.119 | 0.192 | 6.34% | 10.38% | 10.38% | 1.265 | 0.030 |
| 50 | 25 | top 50 reranked | 371.661 | 93.332 | 16.272 | 5.487 | 17.80% | 0.142 | 0.192 | 7.40% | 11.73% | 11.73% | 1.265 | 0.021 |
| 100 | 50 | shared bands | 705.883 | 184.933 | 38.482 | 1.483 | 16.95% | 0.136 | 0.192 | 7.19% | 11.45% | 11.45% | 1.265 | 0.035 |
| 100 | 50 | top 50 reranked | 705.883 | 184.933 | 38.482 | 3.481 | 28.35% | 0.160 | 0.192 | 8.05% | 12.76% | 12.76% | 1.265 | 0.064 |
| 150 | 75 | shared bands | 1005.021 | 278.615 | 34.356 | 1.916 | 22.90% | 0.147 | 0.192 | 7.50% | 12.14% | 12.14% | 1.265 | 0.026 |
| 150 | 75 | top 50 reranked | 1005.021 | 278.615 | 34.356 | 4.855 | 37.35% | 0.169 | 0.192 | 8.40% | 13.21% | 13.21% | 1.265 | 0.064 |
| 200 | 100 | shared bands | 1273.824 | 371.955 | 43.964 | 2.183 | 26.60% | 0.152 | 0.192 | 7.68% | 12.27% | 12.27% | 1.265 | 0.038 |
| 200 | 100 | top 50 reranked | 1273.824 | 371.955 | 43.964 | 4.695 | 41.15% | 0.173 | 0.192 | 8.69% | 13.65% | 13.65% | 1.265 | 0.016 |
| 250 | 125 | shared bands | 1525.147 | 465.349 | 58.858 | 3.429 | 30.00% | 0.156 | 0.192 | 7.97% | 12.77% | 12.77% | 1.265 | 0.048 |
| 250 | 125 | top 50 reranked | 1525.147 | 465.349 | 58.858 | 6.153 | 45.55% | 0.176 | 0.192 | 8.95% | 13.89% | 13.89% | 1.265 | 0.018 |
