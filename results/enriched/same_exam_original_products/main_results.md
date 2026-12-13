# All methods (mean of repetitions)

5 repetitions, up to 3,000 test shoppers per target, signature 200, tokens 'paper', weights 'log count x 1/4/8'. β for B and A+B chosen on separate validation shoppers. scoring_ms = LSH lookup + scoring + ranking per shopper (MinHash of the query not included).

| target | method | AP@5 | AP@5 std | P@5 | Recall@5 | coverage | long_tail | scoring_ms |
|---|---|---|---|---|---|---|---|---|
| paper | Popularity | 3.55% | 0.001 | 5.79% | 5.79% | 0.01% | 0.00% | 1.049 |
| paper | Paper LSH | 4.66% | 0.002 | 7.87% | 7.87% | 2.32% | 5.47% | 1.709 |
| paper | LSH, our action use | 6.49% | 0.002 | 10.66% | 10.66% | 2.31% | 4.54% | 2.593 |
| paper | KG only | 8.82% | 0.003 | 13.05% | 13.05% | 1.16% | 0.52% | 1.066 |
| paper | LSH + KG tokens (A) | 5.42% | 0.001 | 9.37% | 9.37% | 2.19% | 4.21% | 3.029 |
| paper | LSH + KG scoring (B) β=3 | 9.97% | 0.004 | 14.59% | 14.59% | 1.33% | 0.64% | 3.659 |
| paper | LSH + KG (A+B) β=3 | 9.42% | 0.003 | 13.99% | 13.99% | 1.30% | 0.61% | 4.095 |
| intent | Popularity | 2.34% | 0.001 | 3.97% | 10.18% | 0.01% | 0.00% | 1.054 |
| intent | Paper LSH | 2.92% | 0.001 | 4.93% | 14.37% | 2.10% | 4.51% | 1.497 |
| intent | LSH, our action use | 3.99% | 0.002 | 6.67% | 19.59% | 2.05% | 3.66% | 2.495 |
| intent | KG only | 5.02% | 0.001 | 7.65% | 22.25% | 1.12% | 0.37% | 1.011 |
| intent | LSH + KG tokens (A) | 3.19% | 0.001 | 5.58% | 16.49% | 1.96% | 3.31% | 2.935 |
| intent | LSH + KG scoring (B) β=3 | 5.81% | 0.002 | 8.70% | 25.45% | 1.26% | 0.49% | 3.506 |
| intent | LSH + KG (A+B) β=3 | 5.48% | 0.002 | 8.43% | 24.75% | 1.22% | 0.44% | 3.946 |
| light | Popularity | 1.08% | 0.001 | 1.90% | 9.49% | 0.01% | 0.00% | 1.041 |
| light | Paper LSH | 1.66% | 0.001 | 3.00% | 15.02% | 2.08% | 4.36% | 1.469 |
| light | LSH, our action use | 2.27% | 0.001 | 3.96% | 19.79% | 2.08% | 3.62% | 2.492 |
| light | KG only | 2.78% | 0.001 | 4.46% | 22.32% | 1.31% | 0.85% | 1.008 |
| light | LSH + KG tokens (A) | 2.14% | 0.001 | 3.90% | 19.49% | 1.99% | 3.30% | 2.931 |
| light | LSH + KG scoring (B) β=3 | 3.14% | 0.001 | 4.96% | 24.80% | 1.45% | 0.94% | 3.499 |
| light | LSH + KG (A+B) β=3 | 3.01% | 0.001 | 4.85% | 24.27% | 1.44% | 0.88% | 3.939 |
