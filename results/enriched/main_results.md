# All methods (mean of repetitions)

5 repetitions, up to 3,000 test shoppers per target, signature 200, tokens 'paper', weights 'log count x 1/4/8'. β for B and A+B chosen on separate validation shoppers. scoring_ms = LSH lookup + scoring + ranking per shopper (MinHash of the query not included).

| target | method | AP@5 | AP@5 std | P@5 | Recall@5 | coverage | long_tail | scoring_ms |
|---|---|---|---|---|---|---|---|---|
| paper | Popularity | 2.83% | 0.001 | 4.56% | 4.56% | 0.01% | 0.00% | 1.652 |
| paper | Paper LSH | 3.89% | 0.003 | 6.65% | 6.65% | 3.17% | 7.88% | 1.285 |
| paper | LSH, our action use | 5.65% | 0.003 | 9.39% | 9.39% | 3.13% | 6.24% | 2.020 |
| paper | KG only | 7.33% | 0.003 | 10.93% | 10.93% | 1.52% | 0.58% | 0.951 |
| paper | LSH + KG tokens (A) | 4.78% | 0.003 | 8.23% | 8.23% | 2.99% | 5.73% | 1.784 |
| paper | LSH + KG scoring (B) β=3 | 8.53% | 0.004 | 12.57% | 12.57% | 1.75% | 0.70% | 2.971 |
| paper | LSH + KG (A+B) β=3 | 8.10% | 0.004 | 12.04% | 12.04% | 1.71% | 0.68% | 2.735 |
| intent | Popularity | 1.85% | 0.001 | 3.13% | 7.88% | 0.01% | 0.00% | 1.647 |
| intent | Paper LSH | 2.46% | 0.001 | 4.18% | 12.32% | 2.89% | 6.67% | 1.288 |
| intent | LSH, our action use | 3.44% | 0.001 | 5.71% | 16.72% | 2.84% | 5.48% | 2.020 |
| intent | KG only | 4.11% | 0.001 | 6.30% | 18.07% | 1.42% | 0.45% | 0.961 |
| intent | LSH + KG tokens (A) | 2.68% | 0.001 | 4.57% | 13.41% | 2.72% | 5.13% | 1.785 |
| intent | LSH + KG scoring (B) β=3 | 4.90% | 0.001 | 7.29% | 21.14% | 1.62% | 0.54% | 2.981 |
| intent | LSH + KG (A+B) β=3 | 4.50% | 0.001 | 6.94% | 20.04% | 1.57% | 0.50% | 2.746 |
| light | Popularity | 0.90% | 0.001 | 1.59% | 7.96% | 0.01% | 0.00% | 1.645 |
| light | Paper LSH | 1.55% | 0.001 | 2.79% | 13.95% | 2.80% | 6.70% | 1.285 |
| light | LSH, our action use | 2.05% | 0.000 | 3.70% | 18.49% | 2.79% | 5.26% | 2.024 |
| light | KG only | 2.47% | 0.001 | 3.96% | 19.81% | 1.76% | 1.11% | 0.950 |
| light | LSH + KG tokens (A) | 1.93% | 0.000 | 3.53% | 17.65% | 2.63% | 4.88% | 1.788 |
| light | LSH + KG scoring (B) β=3 | 2.81% | 0.001 | 4.54% | 22.71% | 1.94% | 1.21% | 2.974 |
| light | LSH + KG (A+B) β=3 | 2.69% | 0.001 | 4.39% | 21.94% | 1.94% | 1.17% | 2.738 |
