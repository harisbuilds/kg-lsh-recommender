# Star ratings: MinHash tokens x scoring weights (AP@5)

tokens: item = one I: token per rated product (the paper: every rating is a buy); paper = D:/N:/L: + product (1-2 / 3 / 4-5 stars); item+intent = I: for every product plus X: for products rated 4-5 stars.
weights: what a neighbour's rating of 1-2 / 3 / 4 / 5 stars adds to a product.

| tokens | weights | paper AP@5 | intent AP@5 |
|---|---|---|---|
| paper | every rating = a buy (paper) | 0.24% | 0.23% |
| paper | stars 0 / 0.25 / 0.75 / 1 | 0.25% | 0.23% |
| paper | stars 1 / 2 / 3 / 4 | 0.26% | 0.24% |
| item | every rating = a buy (paper) | 0.21% | 0.22% |
| item | stars 0 / 0.25 / 0.75 / 1 | 0.20% | 0.22% |
| item | stars 1 / 2 / 3 / 4 | 0.20% | 0.22% |
| item+intent | every rating = a buy (paper) | 0.18% | 0.18% |
| item+intent | stars 0 / 0.25 / 0.75 / 1 | 0.20% | 0.18% |
| item+intent | stars 1 / 2 / 3 / 4 | 0.20% | 0.19% |
