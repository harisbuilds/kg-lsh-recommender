# Where LSH works and where the KG makes the difference

One repetition (rep 0) of the main experiment, every test shopper scored separately. Numbers are AP@5 unless the column says otherwise. 'LSH ours' = log-damped weights + re-rank 50; 'LSH + KG (B) β=3' = our method. Segment tables use the paper target.

## All targets

| target | Paper LSH | LSH ours | KG only | LSH + KG (B) β=3 |
|---|---|---|---|---|
| paper | 5.21% | 7.13% | 9.38% | 10.46% |
| intent | 3.11% | 4.37% | 5.14% | 6.01% |
| light | 1.69% | 2.36% | 2.97% | 3.35% |

## By history size

| history (products) | shoppers | Paper LSH | LSH ours | KG only | LSH + KG (B) β=3 |
|---|---|---|---|---|---|
| 10-14 | 622 | 6.28% | 7.30% | 9.34% | 10.08% |
| 15-24 | 595 | 5.69% | 7.59% | 10.50% | 11.32% |
| 25-49 | 408 | 4.85% | 7.86% | 9.93% | 11.85% |
| 50-99 | 117 | 4.14% | 7.24% | 12.17% | 13.05% |

## By number of categories the shopper visited

| categories visited | shoppers | Paper LSH | LSH ours | KG only | LSH + KG (B) β=3 |
|---|---|---|---|---|---|
| 1 | 653 | 7.98% | 10.42% | 11.28% | 12.79% |
| 2-3 | 1169 | 5.30% | 7.28% | 9.29% | 10.51% |
| 4-6 | 826 | 3.85% | 5.25% | 8.45% | 9.16% |
| 7+ | 352 | 2.93% | 4.98% | 8.37% | 9.00% |

## By how similar the 10 LSH neighbours are (signature agreement)

| neighbour similarity | shoppers | Paper LSH | LSH ours | KG only | LSH + KG (B) β=3 |
|---|---|---|---|---|---|
| lowest 25% | 759 | 1.68% | 2.02% | 5.14% | 5.52% |
| 2nd | 749 | 3.57% | 5.17% | 7.95% | 8.79% |
| 3rd | 742 | 5.91% | 8.80% | 10.57% | 11.90% |
| highest 25% | 750 | 9.71% | 12.62% | 13.93% | 15.70% |

## By where the hidden products are

| hidden products | shoppers | Paper LSH | LSH ours | KG only | LSH + KG (B) β=3 |
|---|---|---|---|---|---|
| all in visited categories | 2190 | 6.10% | 8.51% | 10.99% | 12.33% |
| some in a category not visited | 810 | 2.77% | 3.41% | 5.04% | 5.39% |

## By popularity of the hidden products

| hidden popularity | shoppers | Paper LSH | LSH ours | KG only | LSH + KG (B) β=3 |
|---|---|---|---|---|---|
| mostly long tail | 220 | 2.06% | 2.65% | 2.60% | 3.27% |
| mixed | 759 | 2.97% | 4.32% | 6.35% | 7.28% |
| all popular | 2021 | 6.39% | 8.68% | 11.26% | 12.44% |

## Smartphones or not

| hidden smartphones | shoppers | Paper LSH | LSH ours | KG only | LSH + KG (B) β=3 |
|---|---|---|---|---|---|
| no smartphones | 1217 | 3.85% | 5.70% | 8.57% | 9.67% |
| some smartphones | 1783 | 6.13% | 8.11% | 9.94% | 10.99% |

## Who gets at least one hit (% of shoppers)

| target | both | neither | only KG | only LSH |
|---|---|---|---|---|
| intent | 18.83% | 54.40% | 14.17% | 12.60% |
| light | 11.80% | 67.17% | 12.10% | 8.93% |
| paper | 29.30% | 40.90% | 18.03% | 11.77% |

## Where the hits of LSH + KG (B) β=3 come from (% of shoppers with a hit)

LSH = the hit is also in LSH-only top 5, KG = also in KG-only top 5, - = in neither (only the combination finds it).

| target | - | KG | LSH | LSH+KG |
|---|---|---|---|---|
| intent | 2.24% | 33.99% | 15.83% | 47.94% |
| light | 3.24% | 38.36% | 14.32% | 44.08% |
| paper | 2.95% | 35.00% | 11.69% | 50.36% |

## What each method recommends (% of recommended products, paper target)

| method | in shopper's own categories | popular (top 10%) | smartphones |
|---|---|---|---|
| Paper LSH | 74.95% | 92.83% | 47.00% |
| LSH ours | 84.85% | 94.08% | 45.81% |
| KG only | 99.74% | 98.76% | 41.99% |
| LSH + KG (B) β=3 | 99.78% | 98.55% | 42.15% |
| hidden (expected) | 88.24% | 87.94% | 43.14% |
