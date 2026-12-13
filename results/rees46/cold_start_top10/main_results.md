# All methods (mean of repetitions)

5 repetitions, up to 3,000 test shoppers per target, signature 200, tokens 'paper', weights 'log count x 1/4/8'. β for B and A+B chosen on separate validation shoppers. scoring_ms = LSH lookup + scoring + ranking per shopper (MinHash of the query not included).

| target | method | AP@10 | AP@10 std | P@10 | Recall@10 | coverage | long_tail | scoring_ms |
|---|---|---|---|---|---|---|---|---|
| paper | Popularity | 2.21% | 0.000 | 4.92% | 9.83% | 0.03% | 0.00% | 0.584 |
| paper | Paper LSH | 3.05% | 0.001 | 6.64% | 13.27% | 8.62% | 7.68% | 1.141 |
| paper | LSH, our action use | 4.20% | 0.002 | 8.63% | 17.25% | 8.59% | 6.80% | 1.955 |
| paper | KG only | 5.45% | 0.001 | 9.94% | 19.89% | 4.63% | 1.56% | 0.400 |
| paper | LSH + KG tokens (A) | 3.73% | 0.001 | 8.03% | 16.07% | 8.10% | 6.11% | 1.649 |
| paper | LSH + KG scoring (B) β=3 | 6.07% | 0.002 | 10.83% | 21.65% | 5.07% | 1.72% | 2.356 |
| paper | LSH + KG (A+B) β=3 | 5.88% | 0.002 | 10.67% | 21.34% | 4.96% | 1.65% | 2.050 |
| paper | KG only, borrowed | 5.45% | 0.001 | 9.94% | 19.89% | 4.68% | 2.12% | 0.000 |
| paper | B, borrowed | 6.07% | 0.002 | 10.83% | 21.66% | 5.11% | 2.09% | 0.000 |
| paper | B, 1 slot for new | 6.03% | 0.002 | 10.66% | 21.31% | 5.27% | 11.44% | 0.000 |
| intent | Popularity | 1.37% | 0.000 | 3.07% | 15.75% | 0.04% | 0.00% | 0.597 |
| intent | Paper LSH | 1.72% | 0.000 | 3.71% | 21.06% | 7.72% | 6.54% | 1.133 |
| intent | LSH, our action use | 2.29% | 0.001 | 4.73% | 27.17% | 7.65% | 5.71% | 1.958 |
| intent | KG only | 2.84% | 0.001 | 5.28% | 30.13% | 4.24% | 1.18% | 0.397 |
| intent | LSH + KG tokens (A) | 1.97% | 0.000 | 4.35% | 24.92% | 7.06% | 4.72% | 1.642 |
| intent | LSH + KG scoring (B) β=3 | 3.22% | 0.000 | 5.77% | 32.97% | 4.62% | 1.37% | 2.355 |
| intent | LSH + KG (A+B) β=3 | 3.11% | 0.000 | 5.71% | 32.56% | 4.51% | 1.22% | 2.039 |
| intent | KG only, borrowed | 2.84% | 0.001 | 5.29% | 30.23% | 4.29% | 1.74% | 0.000 |
| intent | B, borrowed | 3.22% | 0.000 | 5.78% | 33.00% | 4.67% | 1.73% | 0.000 |
| intent | B, 1 slot for new | 3.21% | 0.000 | 5.71% | 32.73% | 4.79% | 11.13% | 0.000 |
| light | Popularity | 0.61% | 0.001 | 1.50% | 15.03% | 0.02% | 0.00% | 0.515 |
| light | Paper LSH | 0.91% | 0.000 | 2.15% | 21.45% | 7.66% | 6.37% | 1.105 |
| light | LSH, our action use | 1.20% | 0.001 | 2.64% | 26.44% | 7.76% | 5.73% | 1.927 |
| light | KG only | 1.54% | 0.001 | 2.99% | 29.90% | 5.14% | 2.22% | 0.375 |
| light | LSH + KG tokens (A) | 1.23% | 0.000 | 2.78% | 27.83% | 7.34% | 5.28% | 1.622 |
| light | LSH + KG scoring (B) β=3 | 1.67% | 0.001 | 3.25% | 32.47% | 5.47% | 2.28% | 2.303 |
| light | LSH + KG (A+B) β=3 | 1.66% | 0.001 | 3.24% | 32.43% | 5.51% | 2.25% | 1.998 |
| light | KG only, borrowed | 1.54% | 0.001 | 3.00% | 30.01% | 5.22% | 3.13% | 0.000 |
| light | B, borrowed | 1.67% | 0.001 | 3.25% | 32.53% | 5.53% | 2.96% | 0.000 |
| light | B, 1 slot for new | 1.67% | 0.001 | 3.28% | 32.75% | 5.67% | 11.91% | 0.000 |
