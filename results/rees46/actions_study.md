# Views, carts and buys: MinHash tokens x scoring weights (AP@5)

tokens: paper = V:/C:/B: per item; item = one I: token per item touched; item+intent = I: for every item plus X: for carted/bought items.
weights: how a neighbour's actions on an item add up.

| tokens | weights | paper AP@5 | intent AP@5 |
|---|---|---|---|
| paper | paper (count x 1/4/8) | 7.02% | 4.37% |
| paper | log count x 1/4/8 | 7.13% | 4.37% |
| paper | once x 1/4/8 | 6.80% | 4.03% |
| paper | once x 1/10/20 | 6.39% | 3.75% |
| item | paper (count x 1/4/8) | 6.85% | 4.34% |
| item | log count x 1/4/8 | 6.75% | 4.26% |
| item | once x 1/4/8 | 6.20% | 3.95% |
| item | once x 1/10/20 | 5.71% | 3.72% |
| item+intent | paper (count x 1/4/8) | 6.94% | 4.40% |
| item+intent | log count x 1/4/8 | 7.03% | 4.31% |
| item+intent | once x 1/4/8 | 6.50% | 3.94% |
| item+intent | once x 1/10/20 | 6.06% | 3.65% |
