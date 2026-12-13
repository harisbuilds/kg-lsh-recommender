# Cold start: new products (no training shopper touched them)

10% of products made new (seed 7); same test shoppers and hidden products as the main run, 5 repetitions, top 10 lists. Weight of a new product: today = 0 (never recommended); borrowed = median weight of existing products with the same category + brand. 1 slot = B's top 9 + the best-matching new product in slot 10. B = LSH ours + 3 x KG. Hidden new products per test shopper: intent 0.19, light 0.11, paper 0.53.

| target | method | AP@10 | Recall@10 | coverage | hidden new found in top 10 (%) | new products in top 10 (%) |
|---|---|---|---|---|---|---|
| paper | Popularity | 2.21% | 9.83% | 0.03% | 0.000 | 0.000 |
| paper | LSH, our action use | 4.20% | 17.25% | 8.59% | 0.000 | 0.000 |
| paper | KG only, today | 5.45% | 19.89% | 4.63% | 0.000 | 0.000 |
| paper | B, today | 6.07% | 21.65% | 5.07% | 0.000 | 0.000 |
| paper | KG only, borrowed | 5.45% | 19.89% | 4.68% | 0.630 | 0.640 |
| paper | B, borrowed | 6.07% | 21.66% | 5.11% | 0.360 | 0.420 |
| paper | B, 1 slot for new | 6.03% | 21.31% | 5.27% | 7.060 | 9.940 |
| intent | Popularity | 1.37% | 15.75% | 0.04% | 0.000 | 0.000 |
| intent | LSH, our action use | 2.29% | 27.17% | 7.65% | 0.000 | 0.000 |
| intent | KG only, today | 2.84% | 30.13% | 4.24% | 0.000 | 0.000 |
| intent | B, today | 3.22% | 32.97% | 4.62% | 0.000 | 0.000 |
| intent | KG only, borrowed | 2.84% | 30.23% | 4.29% | 0.910 | 0.610 |
| intent | B, borrowed | 3.22% | 33.00% | 4.67% | 0.520 | 0.410 |
| intent | B, 1 slot for new | 3.21% | 32.73% | 4.79% | 9.650 | 9.960 |
| light | Popularity | 0.61% | 15.03% | 0.02% | 0.000 | 0.000 |
| light | LSH, our action use | 1.20% | 26.44% | 7.76% | 0.000 | 0.000 |
| light | KG only, today | 1.54% | 29.90% | 5.14% | 0.000 | 0.000 |
| light | B, today | 1.67% | 32.47% | 5.47% | 0.000 | 0.000 |
| light | KG only, borrowed | 1.54% | 30.01% | 5.22% | 1.970 | 1.020 |
| light | B, borrowed | 1.67% | 32.53% | 5.53% | 1.540 | 0.750 |
| light | B, 1 slot for new | 1.67% | 32.75% | 5.67% | 13.610 | 9.950 |
