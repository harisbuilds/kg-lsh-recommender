# Missed products: fit the shopper's profile, but not in the top 5

One repetition (rep 0) of the main experiment, every hidden product of every test shopper. A hidden product **matches the shopper's requirements** if its category was visited in the visible history and its brand or its price band (cheap/mid/premium within the category) was seen too. Rank = position among all products the shopper had not seen (1 = best); 'not scored' = score 0, the method can never recommend it. B = LSH ours + 3 × KG. Numbers are % of hidden products.

## 1. How many hidden products match the shopper's requirements

| target | hidden products | category + brand + price band | category + brand | category + price band | category only | new category | matches requirements (first 3) |
|---|---|---|---|---|---|---|---|
| paper | 15000 | 60.77% | 4.19% | 19.36% | 3.93% | 11.76% | 84.31% |
| intent | 5622 | 75.60% | 3.54% | 12.38% | 1.67% | 6.81% | 91.52% |
| light | 3000 | 52.57% | 6.83% | 19.90% | 7.23% | 13.47% | 79.30% |

## 2. Share of hidden products that Ours (LSH + KG, B) puts in its top 5, by match level

| target | category + brand + price band | category + brand | category + price band | category only | new category |
|---|---|---|---|---|---|
| paper | 23.10% | 2.07% | 6.34% | 0.00% | 0.06% |
| intent | 30.07% | 1.51% | 7.90% | 0.00% | 0.00% |
| light | 45.78% | 4.88% | 11.73% | 0.00% | 0.25% |

## 3. Matching hidden products: where each method ranked them

| target | method | top 5 (hit) | 6-10 | 11-20 | 21-50 | 51-100 | > 100 | not scored | median rank (scored) |
|---|---|---|---|---|---|---|---|---|---|
| paper | Paper LSH | 10.26% | 6.23% | 7.88% | 10.64% | 7.77% | 3.88% | 53.33% | 19 |
| paper | LSH ours | 13.56% | 7.91% | 8.59% | 10.54% | 5.66% | 1.84% | 51.89% | 13 |
| paper | KG only | 16.43% | 8.12% | 10.26% | 15.09% | 11.46% | 38.64% | 0.00% | 51 |
| paper | Ours (LSH + KG, B) | 18.21% | 8.73% | 10.22% | 14.93% | 10.80% | 37.12% | 0.00% | 44 |
| intent | Paper LSH | 15.32% | 7.64% | 8.51% | 11.56% | 6.74% | 4.57% | 45.66% | 15 |
| intent | LSH ours | 21.17% | 8.96% | 8.80% | 10.13% | 5.54% | 2.57% | 42.84% | 9 |
| intent | KG only | 23.03% | 9.27% | 10.01% | 14.09% | 9.80% | 33.80% | 0.00% | 33 |
| intent | Ours (LSH + KG, B) | 25.97% | 9.48% | 10.15% | 12.61% | 9.10% | 32.69% | 0.00% | 27 |
| light | Paper LSH | 19.17% | 8.74% | 9.12% | 11.14% | 6.64% | 2.02% | 43.17% | 11 |
| light | LSH ours | 25.39% | 10.09% | 7.73% | 10.93% | 4.20% | 0.29% | 41.36% | 7 |
| light | KG only | 30.10% | 11.85% | 10.97% | 15.93% | 11.69% | 19.46% | 0.00% | 17 |
| light | Ours (LSH + KG, B) | 33.71% | 11.18% | 10.76% | 15.68% | 10.26% | 18.41% | 0.00% | 14 |

## 4. Matching hidden products found within the top K (recall of matching products)

| target | method | top 5 | top 10 | top 20 | top 50 | top 100 |
|---|---|---|---|---|---|---|
| paper | Paper LSH | 10.26% | 16.49% | 24.37% | 35.01% | 42.78% |
| paper | LSH ours | 13.56% | 21.48% | 30.07% | 40.61% | 46.27% |
| paper | KG only | 16.43% | 24.55% | 34.81% | 49.90% | 61.36% |
| paper | Ours (LSH + KG, B) | 18.21% | 26.94% | 37.16% | 52.08% | 62.88% |
| intent | Paper LSH | 15.32% | 22.95% | 31.47% | 43.03% | 49.78% |
| intent | LSH ours | 21.17% | 30.13% | 38.93% | 49.06% | 54.60% |
| intent | KG only | 23.03% | 32.30% | 42.31% | 56.40% | 66.20% |
| intent | Ours (LSH + KG, B) | 25.97% | 35.45% | 45.60% | 58.21% | 67.31% |
| light | Paper LSH | 19.17% | 27.91% | 37.03% | 48.17% | 54.81% |
| light | LSH ours | 25.39% | 35.48% | 43.21% | 54.14% | 58.34% |
| light | KG only | 30.10% | 41.95% | 52.92% | 68.85% | 80.54% |
| light | Ours (LSH + KG, B) | 33.71% | 44.89% | 55.65% | 71.33% | 81.59% |

## 5. Why Ours (LSH + KG, B) missed matching products (rank > 5)

'Popularity' = number of training shoppers who touched the product.

| (share of missed matching products) | paper | intent | light |
|---|---|---|---|
| missed matching products | 10344 | 3809 | 1577 |
| no LSH neighbour touched it | 61.1% | 54.7% | 56.6% |
| less popular than all 5 recommended | 65.2% | 59.8% | 60.6% |
| lost to products of its own category | 73.0% | 65.1% | 85.9% |
| top 5 has none of its category | 27.0% | 34.9% | 14.1% |
| B never recommends it to any test shopper | 44.5% | 31.0% | 35.8% |
| KG only got it in top 5 | 2.3% | 2.6% | 3.5% |
| LSH ours got it in top 5 | 4.5% | 7.3% | 8.6% |
| median popularity: missed | 3058 | 6541 | 5416 |
| median popularity: weakest recommended | 4856 | 9080 | 6641 |

## 6. Examples (paper target): category, brand and price band all match, Ours (LSH + KG, B) ranked it 6-20

* Shopper 498276996: missed **5700791 auto.accessories.player · sony · $62** (touched by 1613 training shoppers) at rank **17**. B's top 5 instead: 5701086 auto.accessories.player · pioneer · $127 | 5701128 auto.accessories.player · no brand · $51 | 5700384 auto.accessories.player · pioneer · $140 | 5701000 auto.accessories.player · pioneer · $61 | 5700799 auto.accessories.player · kenwood · $64
* Shopper 510447102: missed **1004536 electronics.smartphone · huawei · $746** (touched by 3772 training shoppers) at rank **11**. B's top 5 instead: 1003879 electronics.smartphone · huawei · $540 | 1005115 electronics.smartphone · apple · $949 | 1004849 electronics.smartphone · huawei · $947 | 1003769 electronics.smartphone · huawei · $486 | 1004848 electronics.smartphone · huawei · $694
* Shopper 512364725: missed **1801712 electronics.video.tv · lg · $382** (touched by 5094 training shoppers) at rank **20**. B's top 5 instead: 1801881 electronics.video.tv · samsung · $489 | 1801739 electronics.video.tv · samsung · $282 | 1801882 electronics.video.tv · samsung · $437 | 1801929 electronics.video.tv · samsung · $560 | 1801849 electronics.video.tv · samsung · $617
* Shopper 512381476: missed **3200280 appliances.kitchen.meat_grinder · moulinex · $72** (touched by 1883 training shoppers) at rank **6**. B's top 5 instead: 3200388 appliances.kitchen.meat_grinder · moulinex · $142 | 3200324 appliances.kitchen.meat_grinder · bosch · $211 | 3200312 appliances.kitchen.meat_grinder · philips · $137 | 3200387 appliances.kitchen.meat_grinder · redmond · $98 | 3200427 appliances.kitchen.meat_grinder · moulinex · $124
* Shopper 512382227: missed **1003317 electronics.smartphone · apple · $928** (touched by 55204 training shoppers) at rank **11**. B's top 5 instead: 1005115 electronics.smartphone · apple · $949 | 1005073 electronics.smartphone · samsung · $1133 | 1005124 electronics.smartphone · apple · $1583 | 1005014 electronics.smartphone · samsung · $503 | 1005135 electronics.smartphone · apple · $1665
* Shopper 512393285: missed **1005106 electronics.smartphone · apple · $1453** (touched by 13791 training shoppers) at rank **13**. B's top 5 instead: 1004237 electronics.smartphone · apple · $1091 | 1005115 electronics.smartphone · apple · $949 | 1004249 electronics.smartphone · apple · $722 | 1003317 electronics.smartphone · apple · $928 | 1004246 electronics.smartphone · apple · $750
* Shopper 512401342: missed **7004744 kids.carriage · cybex · $388** (touched by 282 training shoppers) at rank **18**. B's top 5 instead: 1005104 electronics.smartphone · apple · $977 | 1002544 electronics.smartphone · apple · $458 | 1002524 electronics.smartphone · apple · $531 | 1004226 electronics.smartphone · apple · $991 | 1004258 electronics.smartphone · apple · $732
* Shopper 512402341: missed **12100414 kids.skates · segway · $553** (touched by 326 training shoppers) at rank **15**. B's top 5 instead: 12100045 kids.skates · xiaomi · $368 | 12100230 kids.skates · xiaomi · $370 | 12100630 kids.skates · kugoo · $952 | 12100513 kids.skates · maomaoku · $335 | 12100456 kids.skates · kugoo · $260
