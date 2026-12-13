# Cold start: new products (no training shopper touched them)

10% of products made new (seed 7); same test shoppers and hidden products as the main run, 5 repetitions, top 10 lists. Weight of a new product: today = 0 (never recommended); borrowed = median weight of existing products with the same category + brand. 1 slot = B's top 9 + the best-matching new product in slot 10. B = LSH ours + 1 x KG. Hidden new products per test shopper: intent 0.50, light 0.10, paper 0.50.

| target | method | AP@10 | Recall@10 | coverage | hidden new found in top 10 (%) | new products in top 10 (%) |
|---|---|---|---|---|---|---|
| paper | Popularity | 0.08% | 0.39% | 0.00% | 0.000 | 0.000 |
| paper | LSH, our action use | 0.10% | 0.35% | 3.70% | 0.000 | 0.000 |
| paper | KG only, today | 0.20% | 1.06% | 0.89% | 0.000 | 0.000 |
| paper | B, today | 0.24% | 1.19% | 1.10% | 0.000 | 0.000 |
| paper | KG only, borrowed | 0.20% | 1.06% | 0.90% | 0.030 | 0.830 |
| paper | B, borrowed | 0.24% | 1.18% | 1.11% | 0.010 | 0.600 |
| paper | B, 1 slot for new | 0.24% | 1.13% | 1.10% | 0.130 | 10.000 |
| intent | Popularity | 0.07% | 0.38% | 0.00% | 0.000 | 0.000 |
| intent | LSH, our action use | 0.11% | 0.37% | 3.73% | 0.000 | 0.000 |
| intent | KG only, today | 0.22% | 1.14% | 0.91% | 0.000 | 0.000 |
| intent | B, today | 0.25% | 1.23% | 1.23% | 0.000 | 0.000 |
| intent | KG only, borrowed | 0.22% | 1.14% | 0.92% | 0.080 | 0.820 |
| intent | B, borrowed | 0.25% | 1.23% | 1.23% | 0.070 | 0.570 |
| intent | B, 1 slot for new | 0.25% | 1.18% | 1.22% | 0.160 | 10.000 |
| light | Popularity | 0.02% | 0.45% | 0.00% | 0.000 | 0.000 |
| light | LSH, our action use | 0.03% | 0.60% | 3.81% | 0.000 | 0.000 |
| light | KG only, today | 0.07% | 1.89% | 1.18% | 0.000 | 0.000 |
| light | B, today | 0.09% | 2.05% | 1.43% | 0.000 | 0.000 |
| light | KG only, borrowed | 0.07% | 1.88% | 1.19% | 0.130 | 0.960 |
| light | B, borrowed | 0.09% | 2.05% | 1.43% | 0.060 | 0.690 |
| light | B, 1 slot for new | 0.09% | 1.97% | 1.42% | 0.260 | 10.000 |
