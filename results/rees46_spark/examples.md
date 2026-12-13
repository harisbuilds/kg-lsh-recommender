# Example recommendations

Products hidden from a test shopper (expected) next to what the paper's LSH and our method (LSH + KG scoring, B) recommend. ✅ = one of the expected products. These are the first test shoppers of the last repetition, not picked by hand.


## Shopper 523909974 — paper target (5 most-used products hidden)

**What the shopper did (visible, top 6):** construction.tools.pump · forza · $148 (viewed, 2 actions); construction.tools.pump · magnetta · $66 (viewed, 1 actions); construction.tools.pump · huter · $91 (viewed, 1 actions); construction.tools.pump · hyundai · $76 (viewed, 1 actions); construction.tools.pump · no brand · $427 (viewed, 1 actions); apparel.costume · nike · $219 (viewed, 1 actions)

Hits: paper LSH 0/5, ours 0/5

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=1 |
|---|---|---|---|
| 1 | 27700704 construction.tools.pump · firman · $221 | 27700850 construction.tools.pump · hyundai · $90 | 27700660 construction.tools.pump · no brand · $99 |
| 2 | 27701101 construction.tools.pump · senci · $354 | 27700123 construction.tools.pump · no brand · $59 | 27700699 construction.tools.pump · no brand · $67 |
| 3 | 27701172 construction.tools.pump · magnetta · $115 | 27700710 construction.tools.pump · no brand · $106 | 27700695 construction.tools.pump · no brand · $143 |
| 4 | 27701195 construction.tools.pump · firman · $222 | 27700699 construction.tools.pump · no brand · $67 | 27700140 construction.tools.pump · no brand · $34 |
| 5 | 27701197 construction.tools.pump · forza · $188 | 27700695 construction.tools.pump · no brand · $143 | 27700846 construction.tools.pump · hyundai · $72 |

## Shopper 521563052 — paper target (5 most-used products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · apple · $722 (viewed, 2 actions); appliances.personal.scales · scarlett · $13 (viewed, 2 actions); appliances.personal.scales · elenberg · $12 (viewed, 2 actions); appliances.personal.scales · polaris · $21 (viewed, 2 actions); appliances.personal.scales · bene · $11 (viewed, 2 actions); appliances.personal.scales · scarlett · $31 (viewed, 2 actions)

Hits: paper LSH 0/5, ours 1/5

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=1 |
|---|---|---|---|
| 1 | 10900306 appliances.kitchen.mixer · elenberg · $13 | 3101064 appliances.kitchen.blender · philips · $85 | ✅ 11200189 appliances.personal.scales · tefal · $26 |
| 2 | 11200001 appliances.personal.scales · vitek · $15 | 11200277 appliances.personal.scales · saturn · $10 | 11200505 appliances.personal.scales · xiaomi · $20 |
| 3 | 11200189 appliances.personal.scales · tefal · $26 | 3100564 appliances.kitchen.blender · philips · $62 | 11200373 appliances.personal.scales · scarlett · $11 |
| 4 | 11200239 appliances.personal.scales · elenberg · $8 | 11200373 appliances.personal.scales · scarlett · $11 | 11200360 appliances.personal.scales · scarlett · $12 |
| 5 | 11200364 appliances.personal.scales · elenberg · $13 | 11200098 appliances.personal.scales · polaris · $23 | 11200402 appliances.personal.scales · elenberg · $10 |

## Shopper 555039163 — paper target (5 most-used products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · huawei · $128 (viewed, 1 actions); electronics.smartphone · apple · $718 (viewed, 1 actions); electronics.smartphone · huawei · $540 (viewed, 1 actions); electronics.smartphone · meizu · $69 (viewed, 1 actions); electronics.smartphone · huawei · $109 (viewed, 1 actions); electronics.smartphone · huawei · $107 (viewed, 1 actions)

Hits: paper LSH 0/5, ours 1/5

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=1 |
|---|---|---|---|
| 1 | 1002544 electronics.smartphone · apple · $458 | 1004720 electronics.smartphone · huawei · $126 | 1004720 electronics.smartphone · huawei · $126 |
| 2 | 1003195 electronics.smartphone · huawei · $124 | 1004565 electronics.smartphone · huawei · $165 | 1005017 electronics.smartphone · huawei · $91 |
| 3 | 1004237 electronics.smartphone · apple · $1091 | 1005008 electronics.smartphone · xiaomi · $94 | ✅ 1004856 electronics.smartphone · samsung · $128 |
| 4 | 1004767 electronics.smartphone · samsung · $243 | 1004209 electronics.smartphone · samsung · $88 | 1004748 electronics.smartphone · huawei · $127 |
| 5 | 1004856 electronics.smartphone · samsung · $128 | 1002974 electronics.smartphone · huawei · $149 | 1004905 electronics.smartphone · huawei · $107 |

## Shopper 514626940 — paper target (5 most-used products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · oppo · $885 (viewed, 1 actions); electronics.smartphone · huawei · $245 (viewed, 1 actions); electronics.smartphone · samsung · $549 (viewed, 1 actions); electronics.smartphone · oppo · $386 (viewed, 1 actions); electronics.smartphone · xiaomi · $431 (viewed, 1 actions); electronics.smartphone · samsung · $1029 (viewed, 1 actions)

Hits: paper LSH 1/5, ours 1/5

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=1 |
|---|---|---|---|
| 1 | 1003726 electronics.smartphone · sony · $128 | ✅ 1004932 electronics.smartphone · vivo · $437 | ✅ 1004932 electronics.smartphone · vivo · $437 |
| 2 | 1003756 electronics.smartphone · nokia · $72 | 5700922 auto.accessories.player · no brand · $180 | 1005102 electronics.smartphone · xiaomi · $431 |
| 3 | 1004877 electronics.smartphone · xiaomi · $85 | 5700518 auto.accessories.player · no brand · $131 | 1005235 electronics.smartphone · oppo · $463 |
| 4 | 1004932 electronics.smartphone · vivo · $437 | 5701149 auto.accessories.player · no brand · $270 | 1002544 electronics.smartphone · apple · $458 |
| 5 | 1004950 electronics.smartphone · oneplus · $875 | 1004850 electronics.smartphone · huawei · $694 | 1004792 electronics.smartphone · xiaomi · $478 |

## Shopper 522118482 — paper target (5 most-used products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · xiaomi · $112 (viewed, 3 actions); electronics.smartphone · xiaomi · $154 (viewed, 2 actions); electronics.smartphone · samsung · $275 (viewed, 2 actions); electronics.smartphone · xiaomi · $94 (viewed, 2 actions); electronics.smartphone · xiaomi · $203 (viewed, 1 actions); electronics.smartphone · xiaomi · $190 (viewed, 1 actions)

Hits: paper LSH 0/5, ours 0/5

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=1 |
|---|---|---|---|
| 1 | 1004777 electronics.smartphone · xiaomi · $135 | 1005007 electronics.smartphone · xiaomi · $95 | 1005007 electronics.smartphone · xiaomi · $95 |
| 2 | 1004838 electronics.smartphone · oppo · $179 | 1005160 electronics.smartphone · xiaomi · $212 | 1005160 electronics.smartphone · xiaomi · $212 |
| 3 | 1004856 electronics.smartphone · samsung · $128 | 1005159 electronics.smartphone · xiaomi · $212 | 1004794 electronics.smartphone · xiaomi · $219 |
| 4 | 1004873 electronics.smartphone · samsung · $362 | 1005031 electronics.smartphone · xiaomi · $181 | 1005239 electronics.smartphone · xiaomi · $281 |
| 5 | 1005203 electronics.smartphone · xiaomi · $112 | 1004805 electronics.smartphone · xiaomi · $167 | 1005159 electronics.smartphone · xiaomi · $212 |

## Shopper 523909974 — intent target (carted/bought products hidden)

**What the shopper did (visible, top 6):** construction.tools.pump · forza · $188 (viewed, 6 actions); construction.tools.pump · firman · $221 (viewed, 5 actions); construction.tools.pump · senci · $354 (viewed, 2 actions); construction.tools.pump · firman · $222 (viewed, 2 actions); construction.tools.pump · forza · $148 (viewed, 2 actions); construction.tools.pump · magnetta · $66 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=1 |
|---|---|---|---|
| 1 | 27701172 construction.tools.pump · magnetta · $115 | 1004565 electronics.smartphone · huawei · $165 | 27700660 construction.tools.pump · no brand · $99 |
| 2 | — | 27700731 construction.tools.pump · huter · $246 | 27700699 construction.tools.pump · no brand · $67 |
| 3 | — | 27700850 construction.tools.pump · hyundai · $90 | 27700695 construction.tools.pump · no brand · $143 |
| 4 | — | 27700699 construction.tools.pump · no brand · $67 | 27700140 construction.tools.pump · no brand · $34 |
| 5 | — | 27700113 construction.tools.pump · leo · $53 | 27700846 construction.tools.pump · hyundai · $72 |

## Shopper 555039163 — intent target (carted/bought products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · apple · $458 (viewed, 2 actions); electronics.smartphone · apple · $1091 (viewed, 2 actions); electronics.smartphone · samsung · $243 (viewed, 2 actions); electronics.smartphone · huawei · $124 (viewed, 1 actions); electronics.smartphone · huawei · $128 (viewed, 1 actions); electronics.smartphone · apple · $718 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 1/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=1 |
|---|---|---|---|
| 1 | 1004856 electronics.smartphone · samsung · $128 | 1004720 electronics.smartphone · huawei · $126 | 1004720 electronics.smartphone · huawei · $126 |
| 2 | — | 1004990 electronics.smartphone · oppo · $257 | 1005115 electronics.smartphone · apple · $949 |
| 3 | — | 1004565 electronics.smartphone · huawei · $165 | ✅ 1004856 electronics.smartphone · samsung · $128 |
| 4 | — | 1004839 electronics.smartphone · oppo · $179 | 1003306 electronics.smartphone · apple · $578 |
| 5 | — | 1004886 electronics.smartphone · oppo · $129 | 1004249 electronics.smartphone · apple · $722 |

## Shopper 522118482 — intent target (carted/bought products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · samsung · $362 (viewed, 6 actions); electronics.smartphone · xiaomi · $135 (viewed, 5 actions); electronics.smartphone · oppo · $179 (viewed, 4 actions); electronics.smartphone · samsung · $128 (viewed, 4 actions); electronics.smartphone · xiaomi · $112 (viewed, 3 actions); electronics.smartphone · xiaomi · $154 (viewed, 2 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=1 |
|---|---|---|---|
| 1 | 1005203 electronics.smartphone · xiaomi · $112 | 1004026 electronics.smartphone · xiaomi · $141 | 1005006 electronics.smartphone · xiaomi · $86 |
| 2 | — | 1004166 electronics.smartphone · xiaomi · $153 | 1005160 electronics.smartphone · xiaomi · $212 |
| 3 | — | 1005031 electronics.smartphone · xiaomi · $181 | 1004833 electronics.smartphone · samsung · $172 |
| 4 | — | 1004776 electronics.smartphone · xiaomi · $187 | 1004836 electronics.smartphone · samsung · $230 |
| 5 | — | 1004795 electronics.smartphone · xiaomi · $219 | 1004794 electronics.smartphone · xiaomi · $219 |

## Shopper 558735972 — intent target (carted/bought products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · honor · $143 (viewed, 2 actions); electronics.smartphone · huawei · $126 (viewed, 2 actions); electronics.smartphone · samsung · $415 (viewed, 1 actions); electronics.smartphone · sony · $232 (viewed, 1 actions); electronics.smartphone · huawei · $307 (viewed, 1 actions); electronics.smartphone · huawei · $152 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=1 |
|---|---|---|---|
| 1 | 1004805 electronics.smartphone · xiaomi · $167 | 1004856 electronics.smartphone · samsung · $128 | 1004856 electronics.smartphone · samsung · $128 |
| 2 | — | 1005217 electronics.smartphone · xiaomi · $151 | 1004565 electronics.smartphone · huawei · $165 |
| 3 | — | 1004566 electronics.smartphone · huawei · $165 | 1005217 electronics.smartphone · xiaomi · $151 |
| 4 | — | 1004748 electronics.smartphone · huawei · $127 | 1004566 electronics.smartphone · huawei · $165 |
| 5 | — | 1004565 electronics.smartphone · huawei · $165 | 1004785 electronics.smartphone · huawei · $266 |

## Shopper 561364538 — intent target (carted/bought products hidden)

**What the shopper did (visible, top 6):** computers.notebook · dell · $1911 (viewed, 4 actions); electronics.video.projector · optoma · $530 (viewed, 3 actions); computers.notebook · dell · $1669 (viewed, 2 actions); electronics.video.tv · samsung · $282 (viewed, 2 actions); computers.ebooks · amazon · $126 (viewed, 2 actions); furniture.bedroom.bed · no brand · $28 (viewed, 2 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=1 |
|---|---|---|---|
| 1 | 1005116 electronics.smartphone · apple · $1014 | 1004741 electronics.smartphone · xiaomi · $190 | 1801881 electronics.video.tv · samsung · $489 |
| 2 | — | 1004870 electronics.smartphone · samsung · $275 | 1304409 computers.notebook · apple · $1403 |
| 3 | — | 1004785 electronics.smartphone · huawei · $266 | 1801689 electronics.video.tv · samsung · $262 |
| 4 | — | 1004739 electronics.smartphone · xiaomi · $203 | 1305215 computers.notebook · apple · $1210 |
| 5 | — | 1004249 electronics.smartphone · apple · $722 | 1802037 electronics.video.tv · lg · $298 |

## Shopper 555340659 — light shopper (3-9 products, 1 hidden)

**What the shopper did (visible, top 6):** electronics.video.tv · lg · $682 (viewed, 1 actions); electronics.video.tv · lg · $2445 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=1 |
|---|---|---|---|
| 1 | 1801766 electronics.video.tv · artel · $147 | 1801710 electronics.video.tv · lg · $708 | 1801539 electronics.video.tv · lg · $407 |
| 2 | — | 1801881 electronics.video.tv · samsung · $489 | 1801971 electronics.video.tv · lg · $592 |
| 3 | — | 1801690 electronics.video.tv · samsung · $369 | 1801623 electronics.video.tv · lg · $386 |
| 4 | — | 1801540 electronics.video.tv · lg · $746 | 1801555 electronics.video.tv · lg · $459 |
| 5 | — | 1801704 electronics.video.tv · samsung · $412 | 1801784 electronics.video.tv · lg · $520 |

## Shopper 560366173 — light shopper (3-9 products, 1 hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · xiaomi · $306 (viewed, 2 actions); electronics.smartphone · apple · $1174 (viewed, 1 actions); electronics.smartphone · xiaomi · $190 (viewed, 1 actions); electronics.smartphone · xiaomi · $219 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=1 |
|---|---|---|---|
| 1 | 1004837 electronics.smartphone · xiaomi · $335 | 1004794 electronics.smartphone · xiaomi · $219 | 1005160 electronics.smartphone · xiaomi · $212 |
| 2 | — | 1005160 electronics.smartphone · xiaomi · $212 | 1004794 electronics.smartphone · xiaomi · $219 |
| 3 | — | 1004739 electronics.smartphone · xiaomi · $203 | 1004739 electronics.smartphone · xiaomi · $203 |
| 4 | — | 1004740 electronics.smartphone · xiaomi · $219 | 1005159 electronics.smartphone · xiaomi · $212 |
| 5 | — | 1004836 electronics.smartphone · samsung · $230 | 1004740 electronics.smartphone · xiaomi · $219 |

## Shopper 554370740 — light shopper (3-9 products, 1 hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · samsung · $243 (viewed, 1 actions); electronics.smartphone · samsung · $128 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=1 |
|---|---|---|---|
| 1 | 1004873 electronics.smartphone · samsung · $362 | 1004836 electronics.smartphone · samsung · $230 | 1004836 electronics.smartphone · samsung · $230 |
| 2 | — | 1004833 electronics.smartphone · samsung · $172 | 1004833 electronics.smartphone · samsung · $172 |
| 3 | — | 1004809 electronics.smartphone · xiaomi · $124 | 1004750 electronics.smartphone · samsung · $195 |
| 4 | — | 1004792 electronics.smartphone · xiaomi · $478 | 1005100 electronics.smartphone · samsung · $140 |
| 5 | — | 1004750 electronics.smartphone · samsung · $195 | 1004766 electronics.smartphone · samsung · $243 |

## Shopper 527775975 — light shopper (3-9 products, 1 hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · xiaomi · $203 (viewed, 1 actions); electronics.smartphone · xiaomi · $190 (viewed, 1 actions); electronics.smartphone · samsung · $195 (viewed, 1 actions); electronics.smartphone · xiaomi · $167 (viewed, 1 actions); electronics.smartphone · samsung · $275 (viewed, 1 actions); electronics.smartphone · xiaomi · $212 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=1 |
|---|---|---|---|
| 1 | 1004565 electronics.smartphone · huawei · $165 | 1005160 electronics.smartphone · xiaomi · $212 | 1005160 electronics.smartphone · xiaomi · $212 |
| 2 | — | 1004834 electronics.smartphone · samsung · $172 | 1004767 electronics.smartphone · samsung · $243 |
| 3 | — | 1004133 electronics.smartphone · xiaomi · $136 | 1004794 electronics.smartphone · xiaomi · $219 |
| 4 | — | 1005159 electronics.smartphone · xiaomi · $212 | 1005159 electronics.smartphone · xiaomi · $212 |
| 5 | — | 1004794 electronics.smartphone · xiaomi · $219 | 1005031 electronics.smartphone · xiaomi · $181 |

## Shopper 523332617 — light shopper (3-9 products, 1 hidden)

**What the shopper did (visible, top 6):** electronics.video.tv · samsung · $369 (carted, 4 actions); electronics.smartphone · samsung · $128 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=1 |
|---|---|---|---|
| 1 | 1004833 electronics.smartphone · samsung · $172 | 1004767 electronics.smartphone · samsung · $243 | 1801881 electronics.video.tv · samsung · $489 |
| 2 | — | 1801881 electronics.video.tv · samsung · $489 | 1801929 electronics.video.tv · samsung · $560 |
| 3 | — | 1801739 electronics.video.tv · samsung · $282 | 1801882 electronics.video.tv · samsung · $437 |
| 4 | — | 1801882 electronics.video.tv · samsung · $437 | 1801849 electronics.video.tv · samsung · $617 |
| 5 | — | 1801910 electronics.video.tv · samsung · $669 | 1801704 electronics.video.tv · samsung · $412 |
