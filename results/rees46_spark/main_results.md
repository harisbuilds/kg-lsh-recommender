# All methods (mean of repetitions, LSH on Spark)

5 repetitions, up to 3,000 test shoppers per target, signature 200, tokens 'paper', weights 'log count x 1/4/8'. β for B and A+B chosen on separate validation shoppers. scoring_ms = LSH lookup + scoring + ranking per shopper (MinHash of the query not included); the Spark lookup is the batch time divided by the number of queries.

| target | method | AP@5 | AP@5 std | P@5 | Recall@5 | coverage | long_tail | scoring_ms |
|---|---|---|---|---|---|---|---|---|
| paper | Popularity | 3.55% | 0.001 | 5.79% | 5.79% | 0.02% | 0.00% | 0.672 |
| paper | Paper LSH | 7.79% | 0.002 | 12.49% | 12.49% | 5.81% | 7.20% | 3.030 |
| paper | LSH, our action use | 9.11% | 0.003 | 14.45% | 14.45% | 5.48% | 5.92% | 4.215 |
| paper | KG only | 9.53% | 0.003 | 13.96% | 13.96% | 2.78% | 1.04% | 0.442 |
| paper | LSH + KG tokens (A) | 7.95% | 0.003 | 12.97% | 12.97% | 5.54% | 6.37% | 4.976 |
| paper | LSH + KG scoring (B) β=1 | 11.29% | 0.003 | 16.88% | 16.88% | 4.26% | 2.82% | 4.657 |
| paper | LSH + KG (A+B) β=3 | 11.00% | 0.004 | 15.91% | 15.91% | 3.24% | 1.28% | 5.418 |
| intent | Popularity | 2.34% | 0.001 | 3.97% | 10.18% | 0.02% | 0.00% | 0.689 |
| intent | Paper LSH | 4.64% | 0.001 | 7.52% | 22.48% | 5.32% | 6.26% | 2.885 |
| intent | LSH, our action use | 5.46% | 0.002 | 8.72% | 25.95% | 4.96% | 5.11% | 4.134 |
| intent | KG only | 5.33% | 0.001 | 8.04% | 23.30% | 2.60% | 0.79% | 0.429 |
| intent | LSH + KG tokens (A) | 4.59% | 0.002 | 7.60% | 22.53% | 5.09% | 5.51% | 4.919 |
| intent | LSH + KG scoring (B) β=1 | 6.59% | 0.001 | 10.02% | 29.56% | 3.86% | 2.34% | 4.563 |
| intent | LSH + KG (A+B) β=3 | 6.23% | 0.002 | 9.26% | 27.00% | 2.98% | 0.95% | 5.348 |
| light | Popularity | 1.08% | 0.001 | 1.90% | 9.49% | 0.01% | 0.00% | 0.680 |
| light | Paper LSH | 2.61% | 0.001 | 4.55% | 22.74% | 5.11% | 5.68% | 2.882 |
| light | LSH, our action use | 3.00% | 0.001 | 5.12% | 25.59% | 4.88% | 4.56% | 4.132 |
| light | KG only | 3.01% | 0.001 | 4.72% | 23.60% | 3.12% | 1.51% | 0.417 |
| light | LSH + KG tokens (A) | 2.85% | 0.001 | 5.03% | 25.16% | 4.82% | 4.65% | 4.918 |
| light | LSH + KG scoring (B) β=1 | 3.60% | 0.001 | 5.75% | 28.75% | 4.06% | 2.45% | 4.549 |
| light | LSH + KG (A+B) β=1 | 3.35% | 0.000 | 5.58% | 27.91% | 4.11% | 2.79% | 5.335 |
