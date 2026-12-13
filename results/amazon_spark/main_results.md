# All methods (mean of repetitions, LSH on Spark)

5 repetitions, up to 3,000 test shoppers per target, signature 200, tokens 'paper', weights 'stars 1 / 2 / 3 / 4'. β for B and A+B chosen on separate validation shoppers. scoring_ms = LSH lookup + scoring + ranking per shopper (MinHash of the query not included); the Spark lookup is the batch time divided by the number of queries.

| target | method | AP@5 | AP@5 std | P@5 | Recall@5 | coverage | long_tail | scoring_ms |
|---|---|---|---|---|---|---|---|---|
| paper | Popularity | 0.16% | 0.000 | 0.28% | 0.28% | 0.00% | 0.00% | 6.773 |
| paper | Paper LSH | 0.21% | 0.001 | 0.31% | 0.31% | 1.83% | 37.10% | 3.642 |
| paper | LSH, our action use | 0.21% | 0.001 | 0.30% | 0.30% | 1.97% | 37.52% | 3.805 |
| paper | KG only | 0.34% | 0.001 | 0.66% | 0.66% | 0.56% | 0.10% | 16.679 |
| paper | LSH + KG tokens (A) | 0.27% | 0.001 | 0.44% | 0.44% | 1.95% | 30.12% | 4.172 |
| paper | LSH + KG scoring (B) β=1 | 0.43% | 0.001 | 0.77% | 0.77% | 0.76% | 0.97% | 20.484 |
| paper | LSH + KG (A+B) β=1 | 0.39% | 0.001 | 0.71% | 0.71% | 1.03% | 1.56% | 20.851 |
| intent | Popularity | 0.13% | 0.000 | 0.23% | 0.24% | 0.00% | 0.00% | 6.772 |
| intent | Paper LSH | 0.24% | 0.001 | 0.35% | 0.35% | 1.83% | 37.12% | 3.451 |
| intent | LSH, our action use | 0.23% | 0.001 | 0.33% | 0.33% | 1.99% | 38.05% | 3.661 |
| intent | KG only | 0.37% | 0.001 | 0.69% | 0.70% | 0.57% | 0.12% | 16.733 |
| intent | LSH + KG tokens (A) | 0.31% | 0.001 | 0.51% | 0.52% | 1.94% | 30.00% | 4.044 |
| intent | LSH + KG scoring (B) β=1 | 0.46% | 0.001 | 0.81% | 0.82% | 0.82% | 1.35% | 20.394 |
| intent | LSH + KG (A+B) β=1 | 0.44% | 0.001 | 0.80% | 0.81% | 1.05% | 1.61% | 20.777 |
| light | Popularity | 0.04% | 0.000 | 0.07% | 0.36% | 0.00% | 0.00% | 6.714 |
| light | Paper LSH | 0.09% | 0.000 | 0.13% | 0.63% | 1.87% | 38.17% | 3.425 |
| light | LSH, our action use | 0.08% | 0.000 | 0.12% | 0.59% | 2.01% | 38.64% | 3.651 |
| light | KG only | 0.13% | 0.000 | 0.23% | 1.15% | 0.74% | 0.25% | 16.650 |
| light | LSH + KG tokens (A) | 0.11% | 0.000 | 0.17% | 0.87% | 1.98% | 32.08% | 4.030 |
| light | LSH + KG scoring (B) β=0.3 | 0.17% | 0.000 | 0.27% | 1.35% | 1.25% | 3.16% | 20.301 |
| light | LSH + KG (A+B) β=0.3 | 0.16% | 0.000 | 0.28% | 1.39% | 1.36% | 3.60% | 20.681 |
