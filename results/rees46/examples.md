# Example recommendations

Products hidden from a test shopper (expected) next to what the paper's LSH and our method (LSH + KG scoring, B) recommend. ✅ = one of the expected products. These are the first test shoppers of the last repetition, not picked by hand.


## Shopper 523909974 — paper target (5 most-used products hidden)

**What the shopper did (visible, top 6):** construction.tools.pump · forza · $148 (viewed, 2 actions); construction.tools.pump · magnetta · $66 (viewed, 1 actions); construction.tools.pump · huter · $91 (viewed, 1 actions); construction.tools.pump · hyundai · $76 (viewed, 1 actions); construction.tools.pump · no brand · $427 (viewed, 1 actions); apparel.costume · nike · $219 (viewed, 1 actions)

Hits: paper LSH 0/5, ours 0/5

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 27700704 construction.tools.pump · firman · $221 | 1004870 electronics.smartphone · samsung · $275 | 27700699 construction.tools.pump · no brand · $67 |
| 2 | 27701101 construction.tools.pump · senci · $354 | 1004871 electronics.smartphone · samsung · $274 | 27700660 construction.tools.pump · no brand · $99 |
| 3 | 27701172 construction.tools.pump · magnetta · $115 | 5800792 electronics.audio.subwoofer · no brand · $162 | 27700695 construction.tools.pump · no brand · $143 |
| 4 | 27701195 construction.tools.pump · firman · $222 | 27700699 construction.tools.pump · no brand · $67 | 27700710 construction.tools.pump · no brand · $106 |
| 5 | 27701197 construction.tools.pump · forza · $188 | 6800421 computers.components.hdd · transcend · $29 | 27700140 construction.tools.pump · no brand · $34 |

## Shopper 521563052 — paper target (5 most-used products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · apple · $722 (viewed, 2 actions); appliances.personal.scales · scarlett · $13 (viewed, 2 actions); appliances.personal.scales · elenberg · $12 (viewed, 2 actions); appliances.personal.scales · polaris · $21 (viewed, 2 actions); appliances.personal.scales · bene · $11 (viewed, 2 actions); appliances.personal.scales · scarlett · $31 (viewed, 2 actions)

Hits: paper LSH 0/5, ours 1/5

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 10900306 appliances.kitchen.mixer · elenberg · $13 | 3101064 appliances.kitchen.blender · philips · $85 | 11200192 appliances.personal.scales · xiaomi · $45 |
| 2 | 11200001 appliances.personal.scales · vitek · $15 | 1004565 electronics.smartphone · huawei · $165 | ✅ 11200239 appliances.personal.scales · elenberg · $8 |
| 3 | 11200189 appliances.personal.scales · tefal · $26 | 1004856 electronics.smartphone · samsung · $128 | 11200505 appliances.personal.scales · xiaomi · $20 |
| 4 | 11200239 appliances.personal.scales · elenberg · $8 | 1004857 electronics.smartphone · samsung · $128 | 11200402 appliances.personal.scales · elenberg · $10 |
| 5 | 11200364 appliances.personal.scales · elenberg · $13 | 1306650 computers.notebook · acer · $438 | 11100226 appliances.personal.scales · scarlett · $10 |

## Shopper 555039163 — paper target (5 most-used products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · huawei · $128 (viewed, 1 actions); electronics.smartphone · apple · $718 (viewed, 1 actions); electronics.smartphone · huawei · $540 (viewed, 1 actions); electronics.smartphone · meizu · $69 (viewed, 1 actions); electronics.smartphone · huawei · $109 (viewed, 1 actions); electronics.smartphone · huawei · $107 (viewed, 1 actions)

Hits: paper LSH 1/5, ours 1/5

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1002544 electronics.smartphone · apple · $458 | ✅ 1004856 electronics.smartphone · samsung · $128 | 1005006 electronics.smartphone · xiaomi · $86 |
| 2 | 1003195 electronics.smartphone · huawei · $124 | 1004565 electronics.smartphone · huawei · $165 | 1004720 electronics.smartphone · huawei · $126 |
| 3 | 1004237 electronics.smartphone · apple · $1091 | 1004785 electronics.smartphone · huawei · $266 | 1005017 electronics.smartphone · huawei · $91 |
| 4 | 1004767 electronics.smartphone · samsung · $243 | 1004870 electronics.smartphone · samsung · $275 | ✅ 1004856 electronics.smartphone · samsung · $128 |
| 5 | 1004856 electronics.smartphone · samsung · $128 | 1002987 electronics.smartphone · xiaomi · $203 | 1004748 electronics.smartphone · huawei · $127 |

## Shopper 514626940 — paper target (5 most-used products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · oppo · $885 (viewed, 1 actions); electronics.smartphone · huawei · $245 (viewed, 1 actions); electronics.smartphone · samsung · $549 (viewed, 1 actions); electronics.smartphone · oppo · $386 (viewed, 1 actions); electronics.smartphone · xiaomi · $431 (viewed, 1 actions); electronics.smartphone · samsung · $1029 (viewed, 1 actions)

Hits: paper LSH 0/5, ours 0/5

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1003726 electronics.smartphone · sony · $128 | 6100017 auto.accessories.radar · neoline · $109 | 1005014 electronics.smartphone · samsung · $503 |
| 2 | 1003756 electronics.smartphone · nokia · $72 | 1004863 electronics.smartphone · samsung · $170 | 1004659 electronics.smartphone · samsung · $717 |
| 3 | 1004877 electronics.smartphone · xiaomi · $85 | 1004875 electronics.smartphone · samsung · $361 | 1005115 electronics.smartphone · apple · $949 |
| 4 | 1004932 electronics.smartphone · vivo · $437 | 1004785 electronics.smartphone · huawei · $266 | 1005073 electronics.smartphone · samsung · $1133 |
| 5 | 1004950 electronics.smartphone · oneplus · $875 | 1004575 electronics.smartphone · xiaomi · $475 | 1004875 electronics.smartphone · samsung · $361 |

## Shopper 522118482 — paper target (5 most-used products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · xiaomi · $112 (viewed, 3 actions); electronics.smartphone · xiaomi · $154 (viewed, 2 actions); electronics.smartphone · samsung · $275 (viewed, 2 actions); electronics.smartphone · xiaomi · $94 (viewed, 2 actions); electronics.smartphone · xiaomi · $203 (viewed, 1 actions); electronics.smartphone · xiaomi · $190 (viewed, 1 actions)

Hits: paper LSH 1/5, ours 1/5

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1004777 electronics.smartphone · xiaomi · $135 | ✅ 1004838 electronics.smartphone · oppo · $179 | 1005160 electronics.smartphone · xiaomi · $212 |
| 2 | 1004838 electronics.smartphone · oppo · $179 | 1004785 electronics.smartphone · huawei · $266 | ✅ 1004838 electronics.smartphone · oppo · $179 |
| 3 | 1004856 electronics.smartphone · samsung · $128 | 1004991 electronics.smartphone · vivo · $232 | 1005159 electronics.smartphone · xiaomi · $212 |
| 4 | 1004873 electronics.smartphone · samsung · $362 | 1005160 electronics.smartphone · xiaomi · $212 | 1005161 electronics.smartphone · xiaomi · $212 |
| 5 | 1005203 electronics.smartphone · xiaomi · $112 | 1005159 electronics.smartphone · xiaomi · $212 | 1004794 electronics.smartphone · xiaomi · $219 |

## Shopper 523909974 — intent target (carted/bought products hidden)

**What the shopper did (visible, top 6):** construction.tools.pump · forza · $188 (viewed, 6 actions); construction.tools.pump · firman · $221 (viewed, 5 actions); construction.tools.pump · senci · $354 (viewed, 2 actions); construction.tools.pump · firman · $222 (viewed, 2 actions); construction.tools.pump · forza · $148 (viewed, 2 actions); construction.tools.pump · magnetta · $66 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 27701172 construction.tools.pump · magnetta · $115 | 27701193 construction.tools.pump · magnetta · $437 | 27700660 construction.tools.pump · no brand · $99 |
| 2 | — | 27700731 construction.tools.pump · huter · $246 | 27700699 construction.tools.pump · no brand · $67 |
| 3 | — | 1004870 electronics.smartphone · samsung · $275 | 27700140 construction.tools.pump · no brand · $34 |
| 4 | — | 27701104 construction.tools.pump · senci · $264 | 27700695 construction.tools.pump · no brand · $143 |
| 5 | — | 27701103 construction.tools.pump · senci · $431 | 27700137 construction.tools.pump · no brand · $36 |

## Shopper 555039163 — intent target (carted/bought products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · apple · $458 (viewed, 2 actions); electronics.smartphone · apple · $1091 (viewed, 2 actions); electronics.smartphone · samsung · $243 (viewed, 2 actions); electronics.smartphone · huawei · $124 (viewed, 1 actions); electronics.smartphone · huawei · $128 (viewed, 1 actions); electronics.smartphone · apple · $718 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1004856 electronics.smartphone · samsung · $128 | 4700589 auto.accessories.videoregister · xiaomi · $70 | 1005115 electronics.smartphone · apple · $949 |
| 2 | — | 1004833 electronics.smartphone · samsung · $172 | 1004720 electronics.smartphone · huawei · $126 |
| 3 | — | 1004720 electronics.smartphone · huawei · $126 | 1005105 electronics.smartphone · apple · $1349 |
| 4 | — | 1004990 electronics.smartphone · oppo · $257 | 1004249 electronics.smartphone · apple · $722 |
| 5 | — | 1004709 electronics.smartphone · huawei · $149 | 1005135 electronics.smartphone · apple · $1665 |

## Shopper 522118482 — intent target (carted/bought products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · samsung · $362 (viewed, 6 actions); electronics.smartphone · xiaomi · $135 (viewed, 5 actions); electronics.smartphone · oppo · $179 (viewed, 4 actions); electronics.smartphone · samsung · $128 (viewed, 4 actions); electronics.smartphone · xiaomi · $112 (viewed, 3 actions); electronics.smartphone · xiaomi · $154 (viewed, 2 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1005203 electronics.smartphone · xiaomi · $112 | 1004709 electronics.smartphone · huawei · $149 | 1004836 electronics.smartphone · samsung · $230 |
| 2 | — | 1004565 electronics.smartphone · huawei · $165 | 1004833 electronics.smartphone · samsung · $172 |
| 3 | — | 1004720 electronics.smartphone · huawei · $126 | 1005160 electronics.smartphone · xiaomi · $212 |
| 4 | — | 1004321 electronics.smartphone · huawei · $322 | 1004750 electronics.smartphone · samsung · $195 |
| 5 | — | 1004785 electronics.smartphone · huawei · $266 | 1005239 electronics.smartphone · xiaomi · $281 |

## Shopper 558735972 — intent target (carted/bought products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · honor · $143 (viewed, 2 actions); electronics.smartphone · huawei · $126 (viewed, 2 actions); electronics.smartphone · samsung · $415 (viewed, 1 actions); electronics.smartphone · sony · $232 (viewed, 1 actions); electronics.smartphone · huawei · $307 (viewed, 1 actions); electronics.smartphone · huawei · $152 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1004805 electronics.smartphone · xiaomi · $167 | 1004566 electronics.smartphone · huawei · $165 | 1004739 electronics.smartphone · xiaomi · $203 |
| 2 | — | 1004904 electronics.smartphone · huawei · $107 | 1004565 electronics.smartphone · huawei · $165 |
| 3 | — | 12202338 sport.bicycle · torrent · $116 | 1004785 electronics.smartphone · huawei · $266 |
| 4 | — | 1005001 electronics.smartphone · huawei · $92 | 1004870 electronics.smartphone · samsung · $275 |
| 5 | — | 1004565 electronics.smartphone · huawei · $165 | 1004856 electronics.smartphone · samsung · $128 |

## Shopper 561364538 — intent target (carted/bought products hidden)

**What the shopper did (visible, top 6):** computers.notebook · dell · $1911 (viewed, 4 actions); electronics.video.projector · optoma · $530 (viewed, 3 actions); computers.notebook · dell · $1669 (viewed, 2 actions); electronics.video.tv · samsung · $282 (viewed, 2 actions); computers.ebooks · amazon · $126 (viewed, 2 actions); furniture.bedroom.bed · no brand · $28 (viewed, 2 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1005116 electronics.smartphone · apple · $1014 | 1004856 electronics.smartphone · samsung · $128 | 1304409 computers.notebook · apple · $1403 |
| 2 | — | 1004903 electronics.smartphone · huawei · $109 | 1004873 electronics.smartphone · samsung · $362 |
| 3 | — | 1005217 electronics.smartphone · xiaomi · $151 | 1305215 computers.notebook · apple · $1210 |
| 4 | — | 1004873 electronics.smartphone · samsung · $362 | 1801689 electronics.video.tv · samsung · $262 |
| 5 | — | 4804056 electronics.audio.headphone · apple · $161 | 1307054 computers.notebook · apple · $1326 |

## Shopper 555340659 — light shopper (3-9 products, 1 hidden)

**What the shopper did (visible, top 6):** electronics.video.tv · lg · $682 (viewed, 1 actions); electronics.video.tv · lg · $2445 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1801766 electronics.video.tv · artel · $147 | 1802026 electronics.video.tv · samsung · $563 | 1801539 electronics.video.tv · lg · $407 |
| 2 | — | 1801513 electronics.video.tv · haier · $515 | 1801555 electronics.video.tv · lg · $459 |
| 3 | — | 1801696 electronics.video.tv · hisense · $824 | 1801623 electronics.video.tv · lg · $386 |
| 4 | — | 1801881 electronics.video.tv · samsung · $489 | 1801712 electronics.video.tv · lg · $382 |
| 5 | — | 1801849 electronics.video.tv · samsung · $617 | 1802005 electronics.video.tv · lg · $437 |

## Shopper 560366173 — light shopper (3-9 products, 1 hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · xiaomi · $306 (viewed, 2 actions); electronics.smartphone · apple · $1174 (viewed, 1 actions); electronics.smartphone · xiaomi · $190 (viewed, 1 actions); electronics.smartphone · xiaomi · $219 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1004837 electronics.smartphone · xiaomi · $335 | 1005160 electronics.smartphone · xiaomi · $212 | 1004739 electronics.smartphone · xiaomi · $203 |
| 2 | — | 1005239 electronics.smartphone · xiaomi · $281 | 1005160 electronics.smartphone · xiaomi · $212 |
| 3 | — | 1004739 electronics.smartphone · xiaomi · $203 | 1005159 electronics.smartphone · xiaomi · $212 |
| 4 | — | 1004788 electronics.smartphone · xiaomi · $139 | 1005239 electronics.smartphone · xiaomi · $281 |
| 5 | — | 1005156 electronics.smartphone · xiaomi · $322 | 1005161 electronics.smartphone · xiaomi · $212 |

## Shopper 554370740 — light shopper (3-9 products, 1 hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · samsung · $243 (viewed, 1 actions); electronics.smartphone · samsung · $128 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1004873 electronics.smartphone · samsung · $362 | 1004833 electronics.smartphone · samsung · $172 | 1004833 electronics.smartphone · samsung · $172 |
| 2 | — | 1004750 electronics.smartphone · samsung · $195 | 1004836 electronics.smartphone · samsung · $230 |
| 3 | — | 1005100 electronics.smartphone · samsung · $140 | 1004750 electronics.smartphone · samsung · $195 |
| 4 | — | 1004836 electronics.smartphone · samsung · $230 | 1005100 electronics.smartphone · samsung · $140 |
| 5 | — | 1003549 electronics.smartphone · samsung · $412 | 1004870 electronics.smartphone · samsung · $275 |

## Shopper 527775975 — light shopper (3-9 products, 1 hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · xiaomi · $203 (viewed, 1 actions); electronics.smartphone · xiaomi · $190 (viewed, 1 actions); electronics.smartphone · samsung · $195 (viewed, 1 actions); electronics.smartphone · xiaomi · $167 (viewed, 1 actions); electronics.smartphone · samsung · $275 (viewed, 1 actions); electronics.smartphone · xiaomi · $212 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1004565 electronics.smartphone · huawei · $165 | 1005160 electronics.smartphone · xiaomi · $212 | 1005160 electronics.smartphone · xiaomi · $212 |
| 2 | — | 1004767 electronics.smartphone · samsung · $243 | 1004767 electronics.smartphone · samsung · $243 |
| 3 | — | 1004836 electronics.smartphone · samsung · $230 | 1004833 electronics.smartphone · samsung · $172 |
| 4 | — | 1004833 electronics.smartphone · samsung · $172 | 1005159 electronics.smartphone · xiaomi · $212 |
| 5 | — | 1005239 electronics.smartphone · xiaomi · $281 | 1004957 electronics.smartphone · xiaomi · $360 |

## Shopper 523332617 — light shopper (3-9 products, 1 hidden)

**What the shopper did (visible, top 6):** electronics.video.tv · samsung · $369 (carted, 4 actions); electronics.smartphone · samsung · $128 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1004833 electronics.smartphone · samsung · $172 | 1004750 electronics.smartphone · samsung · $195 | 1801929 electronics.video.tv · samsung · $560 |
| 2 | — | 1004785 electronics.smartphone · huawei · $266 | 1801881 electronics.video.tv · samsung · $489 |
| 3 | — | 1004446 electronics.smartphone · samsung · $89 | 1801882 electronics.video.tv · samsung · $437 |
| 4 | — | 1004767 electronics.smartphone · samsung · $243 | 1801849 electronics.video.tv · samsung · $617 |
| 5 | — | 1801929 electronics.video.tv · samsung · $560 | 1801704 electronics.video.tv · samsung · $412 |
