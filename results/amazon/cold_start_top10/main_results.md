# All methods (mean of repetitions)

5 repetitions, up to 3,000 test shoppers per target, signature 200, tokens 'paper', weights 'stars 1 / 2 / 3 / 4'. β for B and A+B chosen on separate validation shoppers. scoring_ms = LSH lookup + scoring + ranking per shopper (MinHash of the query not included).

| target | method | AP@10 | AP@10 std | P@10 | Recall@10 | coverage | long_tail | scoring_ms |
|---|---|---|---|---|---|---|---|---|
| paper | Popularity | 0.08% | 0.000 | 0.20% | 0.39% | 0.00% | 0.00% | 6.151 |
| paper | Paper LSH | 0.10% | 0.000 | 0.17% | 0.34% | 3.18% | 38.79% | 1.585 |
| paper | LSH, our action use | 0.10% | 0.000 | 0.18% | 0.35% | 3.70% | 40.20% | 1.836 |
| paper | KG only | 0.20% | 0.000 | 0.53% | 1.06% | 0.89% | 0.13% | 16.657 |
| paper | LSH + KG tokens (A) | 0.11% | 0.000 | 0.21% | 0.41% | 3.54% | 35.85% | 1.825 |
| paper | LSH + KG scoring (B) β=1 | 0.24% | 0.000 | 0.59% | 1.19% | 1.10% | 0.68% | 18.493 |
| paper | LSH + KG (A+B) β=3 | 0.21% | 0.000 | 0.55% | 1.11% | 1.10% | 0.26% | 18.482 |
| paper | KG only, borrowed | 0.20% | 0.000 | 0.53% | 1.06% | 0.90% | 0.97% | 0.000 |
| paper | B, borrowed | 0.24% | 0.000 | 0.59% | 1.18% | 1.11% | 1.28% | 0.000 |
| paper | B, 1 slot for new | 0.24% | 0.000 | 0.56% | 1.13% | 1.10% | 10.60% | 0.000 |
| intent | Popularity | 0.07% | 0.000 | 0.19% | 0.38% | 0.00% | 0.00% | 6.127 |
| intent | Paper LSH | 0.11% | 0.000 | 0.18% | 0.37% | 3.18% | 38.63% | 1.556 |
| intent | LSH, our action use | 0.11% | 0.000 | 0.18% | 0.37% | 3.73% | 40.27% | 1.800 |
| intent | KG only | 0.22% | 0.000 | 0.56% | 1.14% | 0.91% | 0.17% | 16.522 |
| intent | LSH + KG tokens (A) | 0.12% | 0.000 | 0.23% | 0.46% | 3.56% | 35.98% | 1.794 |
| intent | LSH + KG scoring (B) β=1 | 0.25% | 0.000 | 0.61% | 1.23% | 1.23% | 1.06% | 18.323 |
| intent | LSH + KG (A+B) β=3 | 0.23% | 0.000 | 0.58% | 1.18% | 1.11% | 0.29% | 18.316 |
| intent | KG only, borrowed | 0.22% | 0.000 | 0.56% | 1.14% | 0.92% | 0.98% | 0.000 |
| intent | B, borrowed | 0.25% | 0.000 | 0.61% | 1.23% | 1.23% | 1.64% | 0.000 |
| intent | B, 1 slot for new | 0.25% | 0.000 | 0.58% | 1.18% | 1.22% | 10.91% | 0.000 |
| light | Popularity | 0.02% | 0.000 | 0.05% | 0.45% | 0.00% | 0.00% | 5.988 |
| light | Paper LSH | 0.03% | 0.000 | 0.05% | 0.53% | 3.32% | 39.21% | 1.540 |
| light | LSH, our action use | 0.03% | 0.000 | 0.06% | 0.60% | 3.81% | 40.76% | 1.790 |
| light | KG only | 0.07% | 0.000 | 0.19% | 1.89% | 1.18% | 0.36% | 16.515 |
| light | LSH + KG tokens (A) | 0.04% | 0.000 | 0.08% | 0.77% | 3.59% | 37.74% | 1.781 |
| light | LSH + KG scoring (B) β=1 | 0.09% | 0.000 | 0.20% | 2.05% | 1.43% | 1.52% | 18.305 |
| light | LSH + KG (A+B) β=3 | 0.08% | 0.000 | 0.19% | 1.95% | 1.39% | 0.61% | 18.296 |
| light | KG only, borrowed | 0.07% | 0.000 | 0.19% | 1.88% | 1.19% | 1.31% | 0.000 |
| light | B, borrowed | 0.09% | 0.000 | 0.20% | 2.05% | 1.43% | 2.19% | 0.000 |
| light | B, 1 slot for new | 0.09% | 0.000 | 0.20% | 1.97% | 1.42% | 11.33% | 0.000 |
