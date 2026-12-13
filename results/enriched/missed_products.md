# Missed products: fit the shopper's profile, but not in the top 5

One repetition (rep 0) of the main experiment, every hidden product of every test shopper. A hidden product **matches the shopper's requirements** if its category was visited in the visible history and its brand or its price band (cheap/mid/premium within the category) was seen too. Rank = position among all products the shopper had not seen (1 = best); 'not scored' = score 0, the method can never recommend it. B = LSH ours + 3 × KG. Numbers are % of hidden products.

## 1. How many hidden products match the shopper's requirements

| target | hidden products | category + brand + price band | category + brand | category + price band | category only | new category | matches requirements (first 3) |
|---|---|---|---|---|---|---|---|
| paper | 15000 | 49.95% | 3.83% | 24.43% | 5.25% | 16.55% | 78.20% |
| intent | 5671 | 67.18% | 3.88% | 16.66% | 2.79% | 9.49% | 87.73% |
| light | 3000 | 45.87% | 6.33% | 21.67% | 8.77% | 17.37% | 73.87% |

## 2. Share of hidden products that Ours (LSH + KG, B) puts in its top 5, by match level

| target | category + brand + price band | category + brand | category + price band | category only | new category |
|---|---|---|---|---|---|
| paper | 22.02% | 1.57% | 5.51% | 0.13% | 0.04% |
| intent | 27.32% | 4.55% | 6.46% | 0.00% | 0.00% |
| light | 42.81% | 6.84% | 14.15% | 0.38% | 0.19% |

## 3. Matching hidden products: where each method ranked them

| target | method | top 5 (hit) | 6-10 | 11-20 | 21-50 | 51-100 | > 100 | not scored | median rank (scored) |
|---|---|---|---|---|---|---|---|---|---|
| paper | Paper LSH | 7.82% | 4.91% | 6.49% | 9.43% | 6.85% | 4.69% | 59.81% | 22 |
| paper | LSH ours | 11.52% | 6.68% | 7.39% | 9.28% | 5.53% | 2.18% | 57.42% | 14 |
| paper | KG only | 13.90% | 6.72% | 8.35% | 13.44% | 10.51% | 47.07% | 0.02% | 83 |
| paper | Ours (LSH + KG, B) | 15.87% | 7.14% | 8.49% | 13.28% | 9.83% | 45.38% | 0.02% | 72 |
| intent | Paper LSH | 12.68% | 5.77% | 6.83% | 9.53% | 6.15% | 4.78% | 54.25% | 16 |
| intent | LSH ours | 17.65% | 7.70% | 7.14% | 9.11% | 5.37% | 2.51% | 50.53% | 10 |
| intent | KG only | 19.18% | 7.50% | 8.34% | 12.30% | 9.07% | 43.60% | 0.02% | 62 |
| intent | Ours (LSH + KG, B) | 22.35% | 7.66% | 8.40% | 11.26% | 8.84% | 41.47% | 0.02% | 52 |
| light | Paper LSH | 18.10% | 8.35% | 7.94% | 10.47% | 6.23% | 2.48% | 46.44% | 11 |
| light | LSH ours | 23.83% | 9.79% | 7.85% | 8.89% | 5.05% | 0.45% | 44.13% | 7 |
| light | KG only | 27.53% | 11.28% | 11.01% | 16.83% | 8.80% | 24.46% | 0.09% | 21 |
| light | Ours (LSH + KG, B) | 31.32% | 11.51% | 10.92% | 14.76% | 8.84% | 22.56% | 0.09% | 16 |

## 4. Matching hidden products found within the top K (recall of matching products)

| target | method | top 5 | top 10 | top 20 | top 50 | top 100 |
|---|---|---|---|---|---|---|
| paper | Paper LSH | 7.82% | 12.73% | 19.22% | 28.64% | 35.50% |
| paper | LSH ours | 11.52% | 18.19% | 25.58% | 34.87% | 40.40% |
| paper | KG only | 13.90% | 20.62% | 28.97% | 42.40% | 52.92% |
| paper | Ours (LSH + KG, B) | 15.87% | 23.00% | 31.49% | 44.77% | 54.60% |
| intent | Paper LSH | 12.68% | 18.45% | 25.29% | 34.81% | 40.96% |
| intent | LSH ours | 17.65% | 25.35% | 32.48% | 41.59% | 46.95% |
| intent | KG only | 19.18% | 26.67% | 35.02% | 47.32% | 56.38% |
| intent | Ours (LSH + KG, B) | 22.35% | 30.01% | 38.41% | 49.67% | 58.51% |
| light | Paper LSH | 18.10% | 26.44% | 34.39% | 44.86% | 51.08% |
| light | LSH ours | 23.83% | 33.62% | 41.47% | 50.36% | 55.42% |
| light | KG only | 27.53% | 38.81% | 49.82% | 66.65% | 75.45% |
| light | Ours (LSH + KG, B) | 31.32% | 42.82% | 53.75% | 68.50% | 77.35% |

## 5. Why Ours (LSH + KG, B) missed matching products (rank > 5)

'Popularity' = number of training shoppers who touched the product.

| (share of missed matching products) | paper | intent | light |
|---|---|---|---|
| missed matching products | 9869 | 3863 | 1522 |
| no LSH neighbour touched it | 65.8% | 61.5% | 57.6% |
| less popular than all 5 recommended | 67.5% | 62.4% | 64.7% |
| lost to products of its own category | 65.6% | 56.8% | 83.6% |
| top 5 has none of its category | 34.4% | 43.2% | 16.4% |
| B never recommends it to any test shopper | 52.9% | 42.7% | 43.2% |
| KG only got it in top 5 | 1.8% | 1.8% | 3.1% |
| LSH ours got it in top 5 | 4.3% | 6.8% | 8.9% |
| median popularity: missed | 1779 | 3540 | 3340 |
| median popularity: weakest recommended | 3610 | 4902 | 4808 |

## 6. Examples (paper target): category, brand and price band all match, Ours (LSH + KG, B) ranked it 6-20

* Shopper 488109506: missed **2501301 appliances.kitchen.oven · beko · $212** (touched by 4659 training shoppers) at rank **18**. B's top 5 instead: 10501366 kids.toys · edufun · $98 | 16600209 kids.toys · adil · $115 | 10500704 kids.toys · no brand · $38 | 16600052 kids.toys · no brand · $179 | 9002788 kids.toys · bestoy · $57
* Shopper 489953312: missed **1002099 electronics.smartphone · samsung · $415** (touched by 10736 training shoppers) at rank **19**. B's top 5 instead: 1004858 electronics.smartphone · samsung · $132 | 1004856 electronics.smartphone · samsung · $128 | 1005100 electronics.smartphone · samsung · $140 | 1004767 electronics.smartphone · samsung · $243 | 1004873 electronics.smartphone · samsung · $362
* Shopper 489953312: missed **1003549 electronics.smartphone · samsung · $412** (touched by 19533 training shoppers) at rank **13**. B's top 5 instead: 1004858 electronics.smartphone · samsung · $132 | 1004856 electronics.smartphone · samsung · $128 | 1005100 electronics.smartphone · samsung · $140 | 1004767 electronics.smartphone · samsung · $243 | 1004873 electronics.smartphone · samsung · $362
* Shopper 509877977: missed **1004249 electronics.smartphone · apple · $722** (touched by 94613 training shoppers) at rank **14**. B's top 5 instead: 1004767 electronics.smartphone · samsung · $243 | 1004873 electronics.smartphone · samsung · $362 | 1005159 electronics.smartphone · xiaomi · $212 | 1004870 electronics.smartphone · samsung · $275 | 1004833 electronics.smartphone · samsung · $172
* Shopper 512365729: missed **5000339 appliances.sewing_machine · janome · $133** (touched by 1218 training shoppers) at rank **6**. B's top 5 instead: 5000487 appliances.sewing_machine · janome · $1261 | 5000356 appliances.sewing_machine · janome · $167 | 5000088 appliances.sewing_machine · janome · $294 | 5000475 appliances.sewing_machine · janome · $170 | 5000223 appliances.sewing_machine · janome · $126
* Shopper 512375108: missed **22700062 construction.tools.hand_tools · aeroforce · $217** (touched by 8102 training shoppers) at rank **8**. B's top 5 instead: 22700084 construction.tools.hand_tools · force · $244 | 22700202 construction.tools.hand_tools · stels · $183 | 22700177 construction.tools.hand_tools · stels · $154 | 22700081 construction.tools.hand_tools · stels · $116 | 22700131 construction.tools.hand_tools · stels · $80
* Shopper 512383252: missed **3701190 appliances.environment.vacuum · scarlett · $124** (touched by 1481 training shoppers) at rank **11**. B's top 5 instead: 3701025 appliances.environment.vacuum · tefal · $108 | 3701134 appliances.environment.vacuum · bosch · $106 | 3701318 appliances.environment.vacuum · xiaomi · $195 | 3700683 appliances.environment.vacuum · tefal · $118 | 3700766 appliances.environment.vacuum · samsung · $136
* Shopper 512397768: missed **5100816 electronics.clocks · xiaomi · $30** (touched by 59875 training shoppers) at rank **14**. B's top 5 instead: 1004767 electronics.smartphone · samsung · $243 | 1004870 electronics.smartphone · samsung · $275 | 1004833 electronics.smartphone · samsung · $172 | 1004836 electronics.smartphone · samsung · $230 | 1004858 electronics.smartphone · samsung · $132
