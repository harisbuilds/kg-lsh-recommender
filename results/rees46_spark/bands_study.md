# Spark LSH settings: values per band and bucket cap

Signature 200, paper tokens, top 50 by shared bands reranked to 10. 398,842 indexed shoppers, 3,000 queries (paper target), exact neighbours for 200.
Fewer values per band = bands match more easily = more candidates (better neighbours, slower). bucket_cap: buckets holding more train shoppers are skipped.

| values_per_band | bands | bucket_cap | candidates_per_query | queries_with_neighbours | index_MB | build_s | lookup_ms | neighbour_recall@10 | jaccard_found | jaccard_exact | AP@5 | P@5 | Recall@5 | spark_GB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 100 | 300 | 1273.824 | 1.000 | 371.955 | 45.742 | 6.253 | 41.15% | 0.173 | 0.192 | 8.69% | 13.65% | 13.65% | 0.058 |
| 2 | 100 | 1000 | 2777.752 | 1.000 | 381.872 | 45.834 | 6.819 | 43.85% | 0.175 | 0.192 | 8.63% | 13.65% | 13.65% | 0.023 |
| 3 | 66 | 300 | 230.923 | 0.963 | 338.201 | 29.777 | 3.507 | 21.90% | 0.154 | 0.192 | 7.97% | 12.61% | 12.61% | 0.017 |
| 3 | 66 | 1000 | 394.394 | 0.963 | 340.444 | 31.571 | 3.830 | 21.85% | 0.153 | 0.192 | 7.93% | 12.55% | 12.55% | 0.050 |
| 4 | 50 | 1000 | 48.163 | 0.668 | 260.917 | 25.013 | 2.598 | 9.20% | 0.108 | 0.192 | 5.62% | 8.95% | 8.95% | 0.027 |
