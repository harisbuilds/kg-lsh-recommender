# Views, carts and buys: MinHash tokens x scoring weights (AP@5)

tokens: paper = V:/C:/B: per item; item = one I: token per item touched; item+intent = I: for every item plus X: for carted/bought items.
weights: how a neighbour's actions on an item add up.

| tokens | weights | paper AP@5 | intent AP@5 |
|---|---|---|---|
| paper | paper (count x 1/4/8) | 8.69% | 5.27% |
| paper | log count x 1/4/8 | 8.93% | 5.36% |
| paper | once x 1/4/8 | 8.40% | 4.90% |
| paper | once x 1/10/20 | 8.04% | 4.63% |
| item | paper (count x 1/4/8) | 8.35% | 5.27% |
| item | log count x 1/4/8 | 8.29% | 5.11% |
| item | once x 1/4/8 | 7.87% | 4.73% |
| item | once x 1/10/20 | 7.47% | 4.43% |
| item+intent | paper (count x 1/4/8) | 9.00% | 5.57% |
| item+intent | log count x 1/4/8 | 9.16% | 5.53% |
| item+intent | once x 1/4/8 | 8.72% | 5.11% |
| item+intent | once x 1/10/20 | 8.32% | 4.86% |
