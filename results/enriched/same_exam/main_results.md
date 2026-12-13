# All methods (mean of repetitions)

5 repetitions, up to 3,000 test shoppers per target, signature 200, tokens 'paper', weights 'log count x 1/4/8'. β for B and A+B chosen on separate validation shoppers. scoring_ms = LSH lookup + scoring + ranking per shopper (MinHash of the query not included).

| target | method | AP@5 | AP@5 std | P@5 | Recall@5 | coverage | long_tail | scoring_ms |
|---|---|---|---|---|---|---|---|---|
| paper | Popularity | 3.54% | 0.001 | 5.77% | 5.77% | 0.01% | 0.00% | 1.770 |
| paper | Paper LSH | 4.29% | 0.002 | 7.21% | 7.21% | 2.88% | 6.53% | 1.602 |
| paper | LSH, our action use | 6.07% | 0.002 | 9.96% | 9.96% | 2.83% | 5.27% | 3.143 |
| paper | KG only | 7.89% | 0.003 | 11.67% | 11.67% | 1.47% | 0.45% | 1.040 |
| paper | LSH + KG tokens (A) | 4.98% | 0.001 | 8.63% | 8.63% | 2.69% | 4.92% | 2.795 |
| paper | LSH + KG scoring (B) β=3 | 9.02% | 0.004 | 13.18% | 13.18% | 1.67% | 0.56% | 4.182 |
| paper | LSH + KG (A+B) β=3 | 8.55% | 0.003 | 12.62% | 12.62% | 1.61% | 0.51% | 3.834 |
| intent | Popularity | 2.33% | 0.001 | 3.96% | 10.14% | 0.01% | 0.00% | 1.694 |
| intent | Paper LSH | 2.75% | 0.001 | 4.67% | 13.63% | 2.57% | 5.42% | 1.462 |
| intent | LSH, our action use | 3.81% | 0.002 | 6.39% | 18.74% | 2.48% | 4.30% | 3.055 |
| intent | KG only | 4.66% | 0.001 | 7.10% | 20.73% | 1.36% | 0.33% | 0.970 |
| intent | LSH + KG tokens (A) | 2.98% | 0.001 | 5.20% | 15.38% | 2.42% | 4.27% | 2.717 |
| intent | LSH + KG scoring (B) β=3 | 5.47% | 0.002 | 8.17% | 23.94% | 1.51% | 0.42% | 4.025 |
| intent | LSH + KG (A+B) β=3 | 5.14% | 0.001 | 7.88% | 23.24% | 1.46% | 0.37% | 3.687 |
| light | Popularity | 1.08% | 0.001 | 1.90% | 9.49% | 0.01% | 0.00% | 1.748 |
| light | Paper LSH | 1.55% | 0.000 | 2.80% | 14.01% | 2.60% | 5.58% | 1.458 |
| light | LSH, our action use | 2.13% | 0.001 | 3.78% | 18.89% | 2.58% | 4.36% | 3.053 |
| light | KG only | 2.54% | 0.001 | 4.10% | 20.49% | 1.58% | 0.65% | 0.967 |
| light | LSH + KG tokens (A) | 2.03% | 0.001 | 3.71% | 18.55% | 2.40% | 3.69% | 2.716 |
| light | LSH + KG scoring (B) β=3 | 2.92% | 0.001 | 4.61% | 23.05% | 1.76% | 0.75% | 4.020 |
| light | LSH + KG (A+B) β=3 | 2.78% | 0.001 | 4.49% | 22.43% | 1.73% | 0.72% | 3.683 |
