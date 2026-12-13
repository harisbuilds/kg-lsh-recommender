# Example recommendations

Products hidden from a test shopper (expected) next to what the paper's LSH and our method (LSH + KG scoring, B) recommend. ✅ = one of the expected products. These are the first test shoppers of the last repetition, not picked by hand.


## Shopper 523909974 — paper target (5 most-used products hidden)

**What the shopper did (visible, top 6):** construction.tools.pump · forza · $148 (viewed, 2 actions); construction.tools.pump · magnetta · $66 (viewed, 1 actions); construction.tools.pump · huter · $91 (viewed, 1 actions); construction.tools.pump · hyundai · $76 (viewed, 1 actions); construction.tools.pump · no brand · $427 (viewed, 1 actions); apparel.costume · nike · $219 (viewed, 1 actions)

Hits: paper LSH 0/5, ours 0/5

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 27700704 construction.tools.pump · firman · $221 | 1004870 electronics.smartphone · samsung · $275 | 27700660 construction.tools.pump · no brand · $99 |
| 2 | 27701101 construction.tools.pump · senci · $354 | 1004871 electronics.smartphone · samsung · $274 | 27700695 construction.tools.pump · no brand · $143 |
| 3 | 27701172 construction.tools.pump · magnetta · $115 | 1801940 electronics.video.tv · haier · $232 | 27700699 construction.tools.pump · no brand · $67 |
| 4 | 27701195 construction.tools.pump · firman · $222 | 55000014 apparel.costume · jordan · $190 | 27700714 construction.tools.pump · magnetta · $105 |
| 5 | 27701197 construction.tools.pump · forza · $188 | 10400081 kids.toys · rastar · $20 | 27700044 construction.tools.pump · no brand · $48 |
| 6 | — | 1004496 electronics.smartphone · meizu · $69 | 27700137 construction.tools.pump · no brand · $36 |
| 7 | — | 1801848 electronics.video.tv · tcl · $252 | 27700710 construction.tools.pump · no brand · $106 |
| 8 | — | 6800421 computers.components.hdd · transcend · $29 | 27700140 construction.tools.pump · no brand · $34 |
| 9 | — | 27700048 construction.tools.pump · karcher · $67 | 27700027 construction.tools.pump · no brand · $43 |
| 10 | — | 6800505 computers.components.hdd · transcend · $32 | 27700139 construction.tools.pump · no brand · $35 |

## Shopper 521563052 — paper target (5 most-used products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · apple · $722 (viewed, 2 actions); appliances.personal.scales · scarlett · $13 (viewed, 2 actions); appliances.personal.scales · elenberg · $12 (viewed, 2 actions); appliances.personal.scales · polaris · $21 (viewed, 2 actions); appliances.personal.scales · bene · $11 (viewed, 2 actions); appliances.personal.scales · scarlett · $31 (viewed, 2 actions)

Hits: paper LSH 0/5, ours 2/5

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 10900306 appliances.kitchen.mixer · elenberg · $13 | 3101064 appliances.kitchen.blender · philips · $85 | 11200192 appliances.personal.scales · xiaomi · $45 |
| 2 | 11200001 appliances.personal.scales · vitek · $15 | 1004565 electronics.smartphone · huawei · $165 | ✅ 11200239 appliances.personal.scales · elenberg · $8 |
| 3 | 11200189 appliances.personal.scales · tefal · $26 | 1004856 electronics.smartphone · samsung · $128 | 11200505 appliances.personal.scales · xiaomi · $20 |
| 4 | 11200239 appliances.personal.scales · elenberg · $8 | 1004857 electronics.smartphone · samsung · $128 | 11200402 appliances.personal.scales · elenberg · $10 |
| 5 | 11200364 appliances.personal.scales · elenberg · $13 | 1306650 computers.notebook · acer · $438 | 11100226 appliances.personal.scales · scarlett · $10 |
| 6 | — | 4803977 electronics.audio.headphone · samsung · $107 | 11200373 appliances.personal.scales · scarlett · $11 |
| 7 | — | 3100917 appliances.kitchen.blender · redmond · $59 | ✅ 11200364 appliances.personal.scales · elenberg · $13 |
| 8 | — | 2800037 appliances.kitchen.refrigerators · midea · $200 | 11200469 appliances.personal.scales · elenberg · $14 |
| 9 | — | 11100133 appliances.personal.scales · elenberg · $10 | 11100133 appliances.personal.scales · elenberg · $10 |
| 10 | — | 11100221 appliances.personal.scales · redmond · $20 | 11200406 appliances.personal.scales · scarlett · $9 |

## Shopper 555039163 — paper target (5 most-used products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · huawei · $128 (viewed, 1 actions); electronics.smartphone · apple · $718 (viewed, 1 actions); electronics.smartphone · huawei · $540 (viewed, 1 actions); electronics.smartphone · meizu · $69 (viewed, 1 actions); electronics.smartphone · huawei · $109 (viewed, 1 actions); electronics.smartphone · huawei · $107 (viewed, 1 actions)

Hits: paper LSH 0/5, ours 1/5

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1002544 electronics.smartphone · apple · $458 | 1004565 electronics.smartphone · huawei · $165 | 1004565 electronics.smartphone · huawei · $165 |
| 2 | 1003195 electronics.smartphone · huawei · $124 | 1004785 electronics.smartphone · huawei · $266 | 1004720 electronics.smartphone · huawei · $126 |
| 3 | 1004237 electronics.smartphone · apple · $1091 | 6301923 appliances.kitchen.kettle · elenberg · $13 | 1005006 electronics.smartphone · xiaomi · $86 |
| 4 | 1004767 electronics.smartphone · samsung · $243 | 1003768 electronics.smartphone · huawei · $486 | ✅ 1004856 electronics.smartphone · samsung · $128 |
| 5 | 1004856 electronics.smartphone · samsung · $128 | 1004870 electronics.smartphone · samsung · $275 | 1005017 electronics.smartphone · huawei · $91 |
| 6 | — | 1004708 electronics.smartphone · huawei · $152 | 1004748 electronics.smartphone · huawei · $127 |
| 7 | — | 1003153 electronics.smartphone · huawei · $149 | 1004905 electronics.smartphone · huawei · $107 |
| 8 | — | 1004322 electronics.smartphone · huawei · $334 | 1005018 electronics.smartphone · huawei · $92 |
| 9 | — | 1004741 electronics.smartphone · xiaomi · $190 | 1003768 electronics.smartphone · huawei · $486 |
| 10 | — | 1004781 electronics.smartphone · huawei · $255 | 1004785 electronics.smartphone · huawei · $266 |

## Shopper 514626940 — paper target (5 most-used products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · oppo · $885 (viewed, 1 actions); electronics.smartphone · huawei · $245 (viewed, 1 actions); electronics.smartphone · samsung · $549 (viewed, 1 actions); electronics.smartphone · oppo · $386 (viewed, 1 actions); electronics.smartphone · xiaomi · $431 (viewed, 1 actions); electronics.smartphone · samsung · $1029 (viewed, 1 actions)

Hits: paper LSH 0/5, ours 0/5

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1003726 electronics.smartphone · sony · $128 | 6100017 auto.accessories.radar · neoline · $109 | 1004659 electronics.smartphone · samsung · $717 |
| 2 | 1003756 electronics.smartphone · nokia · $72 | 1004863 electronics.smartphone · samsung · $170 | 1005115 electronics.smartphone · apple · $949 |
| 3 | 1004877 electronics.smartphone · xiaomi · $85 | 1004767 electronics.smartphone · samsung · $243 | 1005105 electronics.smartphone · apple · $1349 |
| 4 | 1004932 electronics.smartphone · vivo · $437 | 1004741 electronics.smartphone · xiaomi · $190 | 1004249 electronics.smartphone · apple · $722 |
| 5 | 1004950 electronics.smartphone · oneplus · $875 | 40900002 construction.tools.painting · bosch · $144 | 1004665 electronics.smartphone · samsung · $782 |
| 6 | — | 22600026 auto.accessories.compressor · no brand · $33 | 1003549 electronics.smartphone · samsung · $412 |
| 7 | — | 1004768 electronics.smartphone · samsung · $243 | 1005186 electronics.smartphone · samsung · $772 |
| 8 | — | 1005160 electronics.smartphone · xiaomi · $212 | 1002544 electronics.smartphone · apple · $458 |
| 9 | — | 6100140 auto.accessories.radar · neoline · $140 | 1004505 electronics.smartphone · xiaomi · $553 |
| 10 | — | 1003317 electronics.smartphone · apple · $928 | 1005135 electronics.smartphone · apple · $1665 |

## Shopper 522118482 — paper target (5 most-used products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · xiaomi · $112 (viewed, 3 actions); electronics.smartphone · xiaomi · $154 (viewed, 2 actions); electronics.smartphone · samsung · $275 (viewed, 2 actions); electronics.smartphone · xiaomi · $94 (viewed, 2 actions); electronics.smartphone · xiaomi · $203 (viewed, 1 actions); electronics.smartphone · xiaomi · $190 (viewed, 1 actions)

Hits: paper LSH 2/5, ours 1/5

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1004777 electronics.smartphone · xiaomi · $135 | ✅ 1004838 electronics.smartphone · oppo · $179 | 1005160 electronics.smartphone · xiaomi · $212 |
| 2 | 1004838 electronics.smartphone · oppo · $179 | 1004785 electronics.smartphone · huawei · $266 | 1005159 electronics.smartphone · xiaomi · $212 |
| 3 | 1004856 electronics.smartphone · samsung · $128 | 1005160 electronics.smartphone · xiaomi · $212 | ✅ 1004838 electronics.smartphone · oppo · $179 |
| 4 | 1004873 electronics.smartphone · samsung · $362 | 1005159 electronics.smartphone · xiaomi · $212 | 1005161 electronics.smartphone · xiaomi · $212 |
| 5 | 1005203 electronics.smartphone · xiaomi · $112 | ✅ 1004856 electronics.smartphone · samsung · $128 | 1004794 electronics.smartphone · xiaomi · $219 |
| 6 | — | 1005239 electronics.smartphone · xiaomi · $281 | 1004957 electronics.smartphone · xiaomi · $360 |
| 7 | — | 1003525 electronics.smartphone · oneplus · $411 | 1004833 electronics.smartphone · samsung · $172 |
| 8 | — | 1002629 electronics.smartphone · apple · $358 | 1005239 electronics.smartphone · xiaomi · $281 |
| 9 | — | 1005031 electronics.smartphone · xiaomi · $181 | 1005031 electronics.smartphone · xiaomi · $181 |
| 10 | — | 1002923 electronics.smartphone · huawei · $171 | 1004565 electronics.smartphone · huawei · $165 |

## Shopper 523909974 — intent target (carted/bought products hidden)

**What the shopper did (visible, top 6):** construction.tools.pump · forza · $188 (viewed, 6 actions); construction.tools.pump · firman · $221 (viewed, 5 actions); construction.tools.pump · senci · $354 (viewed, 2 actions); construction.tools.pump · firman · $222 (viewed, 2 actions); construction.tools.pump · forza · $148 (viewed, 2 actions); construction.tools.pump · magnetta · $66 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 27701172 construction.tools.pump · magnetta · $115 | 27701193 construction.tools.pump · magnetta · $437 | 27700660 construction.tools.pump · no brand · $99 |
| 2 | — | 27700731 construction.tools.pump · huter · $246 | 27700695 construction.tools.pump · no brand · $143 |
| 3 | — | 1004870 electronics.smartphone · samsung · $275 | 27700699 construction.tools.pump · no brand · $67 |
| 4 | — | 27701104 construction.tools.pump · senci · $264 | 27700149 construction.tools.pump · karcher · $182 |
| 5 | — | 27701103 construction.tools.pump · senci · $431 | 27700140 construction.tools.pump · no brand · $34 |
| 6 | — | 27701196 construction.tools.pump · tarlan · $384 | 27700018 construction.tools.pump · gardena · $259 |
| 7 | — | 27700721 construction.tools.pump · lutian · $472 | 27700044 construction.tools.pump · no brand · $48 |
| 8 | — | 27701102 construction.tools.pump · senci · $351 | 27700137 construction.tools.pump · no brand · $36 |
| 9 | — | 1004565 electronics.smartphone · huawei · $165 | 27700714 construction.tools.pump · magnetta · $105 |
| 10 | — | 1004871 electronics.smartphone · samsung · $274 | 27700710 construction.tools.pump · no brand · $106 |

## Shopper 555039163 — intent target (carted/bought products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · apple · $458 (viewed, 2 actions); electronics.smartphone · apple · $1091 (viewed, 2 actions); electronics.smartphone · samsung · $243 (viewed, 2 actions); electronics.smartphone · huawei · $124 (viewed, 1 actions); electronics.smartphone · huawei · $128 (viewed, 1 actions); electronics.smartphone · apple · $718 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 1/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1004856 electronics.smartphone · samsung · $128 | 4700589 auto.accessories.videoregister · xiaomi · $70 | 1005115 electronics.smartphone · apple · $949 |
| 2 | — | 1004833 electronics.smartphone · samsung · $172 | 1004720 electronics.smartphone · huawei · $126 |
| 3 | — | 1004720 electronics.smartphone · huawei · $126 | 1005105 electronics.smartphone · apple · $1349 |
| 4 | — | 1004990 electronics.smartphone · oppo · $257 | 1004249 electronics.smartphone · apple · $722 |
| 5 | — | 1004709 electronics.smartphone · huawei · $149 | 1005135 electronics.smartphone · apple · $1665 |
| 6 | — | 1003705 electronics.smartphone · huawei · $154 | 1004565 electronics.smartphone · huawei · $165 |
| 7 | — | 1004708 electronics.smartphone · huawei · $152 | ✅ 1004856 electronics.smartphone · samsung · $128 |
| 8 | — | 1004886 electronics.smartphone · oppo · $129 | 1003306 electronics.smartphone · apple · $578 |
| 9 | — | 1004839 electronics.smartphone · oppo · $179 | 1004258 electronics.smartphone · apple · $732 |
| 10 | — | 1004834 electronics.smartphone · samsung · $172 | 1004246 electronics.smartphone · apple · $750 |

## Shopper 522118482 — intent target (carted/bought products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · samsung · $362 (viewed, 6 actions); electronics.smartphone · xiaomi · $135 (viewed, 5 actions); electronics.smartphone · oppo · $179 (viewed, 4 actions); electronics.smartphone · samsung · $128 (viewed, 4 actions); electronics.smartphone · xiaomi · $112 (viewed, 3 actions); electronics.smartphone · xiaomi · $154 (viewed, 2 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1005203 electronics.smartphone · xiaomi · $112 | 1004833 electronics.smartphone · samsung · $172 | 1004833 electronics.smartphone · samsung · $172 |
| 2 | — | 1004785 electronics.smartphone · huawei · $266 | 1005160 electronics.smartphone · xiaomi · $212 |
| 3 | — | 1004709 electronics.smartphone · huawei · $149 | 1004750 electronics.smartphone · samsung · $195 |
| 4 | — | 1005003 electronics.smartphone · huawei · $231 | 1005100 electronics.smartphone · samsung · $140 |
| 5 | — | 1002544 electronics.smartphone · apple · $458 | 1004957 electronics.smartphone · xiaomi · $360 |
| 6 | — | 1004209 electronics.smartphone · samsung · $88 | 1005159 electronics.smartphone · xiaomi · $212 |
| 7 | — | 1004249 electronics.smartphone · apple · $722 | 1005239 electronics.smartphone · xiaomi · $281 |
| 8 | — | 1004565 electronics.smartphone · huawei · $165 | 1005161 electronics.smartphone · xiaomi · $212 |
| 9 | — | 1004617 electronics.smartphone · xiaomi · $499 | 1005031 electronics.smartphone · xiaomi · $181 |
| 10 | — | 1004659 electronics.smartphone · samsung · $717 | 1004794 electronics.smartphone · xiaomi · $219 |

## Shopper 558735972 — intent target (carted/bought products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · honor · $143 (viewed, 2 actions); electronics.smartphone · huawei · $126 (viewed, 2 actions); electronics.smartphone · samsung · $415 (viewed, 1 actions); electronics.smartphone · sony · $232 (viewed, 1 actions); electronics.smartphone · huawei · $307 (viewed, 1 actions); electronics.smartphone · huawei · $152 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1004805 electronics.smartphone · xiaomi · $167 | 3900883 appliances.environment.water_heater · garanterm · $95 | 1004565 electronics.smartphone · huawei · $165 |
| 2 | — | 1004856 electronics.smartphone · samsung · $128 | 1004785 electronics.smartphone · huawei · $266 |
| 3 | — | 1004905 electronics.smartphone · huawei · $107 | 1004856 electronics.smartphone · samsung · $128 |
| 4 | — | 1004904 electronics.smartphone · huawei · $107 | 1004566 electronics.smartphone · huawei · $165 |
| 5 | — | 1005006 electronics.smartphone · xiaomi · $86 | 1004781 electronics.smartphone · huawei · $255 |
| 6 | — | 1004564 electronics.smartphone · meizu · $128 | 1004833 electronics.smartphone · samsung · $172 |
| 7 | — | 1004709 electronics.smartphone · huawei · $149 | 1005003 electronics.smartphone · huawei · $231 |
| 8 | — | 1004748 electronics.smartphone · huawei · $127 | 1004709 electronics.smartphone · huawei · $149 |
| 9 | — | 1004838 electronics.smartphone · oppo · $179 | 1004870 electronics.smartphone · samsung · $275 |
| 10 | — | 1004833 electronics.smartphone · samsung · $172 | 1005100 electronics.smartphone · samsung · $140 |

## Shopper 561364538 — intent target (carted/bought products hidden)

**What the shopper did (visible, top 6):** computers.notebook · dell · $1911 (viewed, 4 actions); electronics.video.projector · optoma · $530 (viewed, 3 actions); computers.notebook · dell · $1669 (viewed, 2 actions); electronics.video.tv · samsung · $282 (viewed, 2 actions); computers.ebooks · amazon · $126 (viewed, 2 actions); furniture.bedroom.bed · no brand · $28 (viewed, 2 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1005116 electronics.smartphone · apple · $1014 | 1004856 electronics.smartphone · samsung · $128 | 1801689 electronics.video.tv · samsung · $262 |
| 2 | — | 1004903 electronics.smartphone · huawei · $109 | 1305215 computers.notebook · apple · $1210 |
| 3 | — | 1004739 electronics.smartphone · xiaomi · $203 | 1306133 computers.notebook · xiaomi · $1145 |
| 4 | — | 1004873 electronics.smartphone · samsung · $362 | 1307051 computers.notebook · apple · $1768 |
| 5 | — | 11700192 electronics.audio.acoustic · m-audio · $113 | 1004873 electronics.smartphone · samsung · $362 |
| 6 | — | 1801539 electronics.video.tv · lg · $407 | 1306310 computers.notebook · apple · $1390 |
| 7 | — | 1801543 electronics.video.tv · lg · $486 | 1004833 electronics.smartphone · samsung · $172 |
| 8 | — | 11600018 computers.desktop · sven · $51 | 1004870 electronics.smartphone · samsung · $275 |
| 9 | — | 29502740 appliances.kitchen.toster · natrol · $12 | 1306546 computers.notebook · dell · $1596 |
| 10 | — | 1004158 electronics.smartphone · samsung · $734 | 1305833 computers.notebook · dell · $1113 |

## Shopper 555340659 — light shopper (3-9 products, 1 hidden)

**What the shopper did (visible, top 6):** electronics.video.tv · lg · $682 (viewed, 1 actions); electronics.video.tv · lg · $2445 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1801766 electronics.video.tv · artel · $147 | 1802026 electronics.video.tv · samsung · $563 | 1801539 electronics.video.tv · lg · $407 |
| 2 | — | 1801513 electronics.video.tv · haier · $515 | 1801555 electronics.video.tv · lg · $459 |
| 3 | — | 1801696 electronics.video.tv · hisense · $824 | 1801712 electronics.video.tv · lg · $382 |
| 4 | — | 1801699 electronics.video.tv · haier · $180 | 1802005 electronics.video.tv · lg · $437 |
| 5 | — | 1801995 electronics.video.tv · haier · $180 | 1801784 electronics.video.tv · lg · $520 |
| 6 | — | 1801507 electronics.video.tv · philips · $563 | 1801543 electronics.video.tv · lg · $486 |
| 7 | — | 1801908 electronics.video.tv · samsung · $848 | 1801971 electronics.video.tv · lg · $592 |
| 8 | — | 1801512 electronics.video.tv · haier · $901 | 1802037 electronics.video.tv · lg · $298 |
| 9 | — | 1801960 electronics.video.tv · haier · $335 | 1801881 electronics.video.tv · samsung · $489 |
| 10 | — | 5700635 auto.accessories.player · no brand · $219 | 1801561 electronics.video.tv · lg · $553 |

## Shopper 560366173 — light shopper (3-9 products, 1 hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · xiaomi · $306 (viewed, 2 actions); electronics.smartphone · apple · $1174 (viewed, 1 actions); electronics.smartphone · xiaomi · $190 (viewed, 1 actions); electronics.smartphone · xiaomi · $219 (viewed, 1 actions)

Hits: paper LSH 1/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1004837 electronics.smartphone · xiaomi · $335 | 1005160 electronics.smartphone · xiaomi · $212 | 1004739 electronics.smartphone · xiaomi · $203 |
| 2 | — | 1004739 electronics.smartphone · xiaomi · $203 | 1005160 electronics.smartphone · xiaomi · $212 |
| 3 | — | 1005239 electronics.smartphone · xiaomi · $281 | 1005159 electronics.smartphone · xiaomi · $212 |
| 4 | — | 1004794 electronics.smartphone · xiaomi · $219 | 1005239 electronics.smartphone · xiaomi · $281 |
| 5 | — | 1005156 electronics.smartphone · xiaomi · $322 | 1005161 electronics.smartphone · xiaomi · $212 |
| 6 | — | 1802074 electronics.video.tv · philips · $656 | 1004794 electronics.smartphone · xiaomi · $219 |
| 7 | — | 1005159 electronics.smartphone · xiaomi · $212 | 1005157 electronics.smartphone · xiaomi · $270 |
| 8 | — | 1005157 electronics.smartphone · xiaomi · $270 | 1004957 electronics.smartphone · xiaomi · $360 |
| 9 | — | ✅ 1004837 electronics.smartphone · xiaomi · $335 | 1005031 electronics.smartphone · xiaomi · $181 |
| 10 | — | 1002987 electronics.smartphone · xiaomi · $203 | 1005217 electronics.smartphone · xiaomi · $151 |

## Shopper 554370740 — light shopper (3-9 products, 1 hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · samsung · $243 (viewed, 1 actions); electronics.smartphone · samsung · $128 (viewed, 1 actions)

Hits: paper LSH 1/1, ours 1/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1004873 electronics.smartphone · samsung · $362 | 1004750 electronics.smartphone · samsung · $195 | 1004833 electronics.smartphone · samsung · $172 |
| 2 | — | 1005100 electronics.smartphone · samsung · $140 | 1004870 electronics.smartphone · samsung · $275 |
| 3 | — | 1004833 electronics.smartphone · samsung · $172 | 1005100 electronics.smartphone · samsung · $140 |
| 4 | — | 1003549 electronics.smartphone · samsung · $412 | 1004750 electronics.smartphone · samsung · $195 |
| 5 | — | 1004436 electronics.smartphone · samsung · $190 | ✅ 1004873 electronics.smartphone · samsung · $362 |
| 6 | — | 1004708 electronics.smartphone · huawei · $152 | 1004209 electronics.smartphone · samsung · $88 |
| 7 | — | 1004795 electronics.smartphone · xiaomi · $219 | 1004872 electronics.smartphone · samsung · $274 |
| 8 | — | ✅ 1004873 electronics.smartphone · samsung · $362 | 1004766 electronics.smartphone · samsung · $243 |
| 9 | — | 6200885 appliances.environment.air_heater · oasis · $10 | 1004858 electronics.smartphone · samsung · $132 |
| 10 | — | 1002547 electronics.smartphone · apple · $466 | 1004857 electronics.smartphone · samsung · $128 |

## Shopper 527775975 — light shopper (3-9 products, 1 hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · xiaomi · $203 (viewed, 1 actions); electronics.smartphone · xiaomi · $190 (viewed, 1 actions); electronics.smartphone · samsung · $195 (viewed, 1 actions); electronics.smartphone · xiaomi · $167 (viewed, 1 actions); electronics.smartphone · samsung · $275 (viewed, 1 actions); electronics.smartphone · xiaomi · $212 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1004565 electronics.smartphone · huawei · $165 | 1004777 electronics.smartphone · xiaomi · $135 | 1004767 electronics.smartphone · samsung · $243 |
| 2 | — | 1004767 electronics.smartphone · samsung · $243 | 1005160 electronics.smartphone · xiaomi · $212 |
| 3 | — | 1005160 electronics.smartphone · xiaomi · $212 | 1004833 electronics.smartphone · samsung · $172 |
| 4 | — | 1004795 electronics.smartphone · xiaomi · $219 | 1005159 electronics.smartphone · xiaomi · $212 |
| 5 | — | 1004833 electronics.smartphone · samsung · $172 | 1004957 electronics.smartphone · xiaomi · $360 |
| 6 | — | 1004873 electronics.smartphone · samsung · $362 | 1005239 electronics.smartphone · xiaomi · $281 |
| 7 | — | 1004768 electronics.smartphone · samsung · $243 | 1005031 electronics.smartphone · xiaomi · $181 |
| 8 | — | 1005159 electronics.smartphone · xiaomi · $212 | 1004794 electronics.smartphone · xiaomi · $219 |
| 9 | — | 1005239 electronics.smartphone · xiaomi · $281 | 1004873 electronics.smartphone · samsung · $362 |
| 10 | — | 1002544 electronics.smartphone · apple · $458 | 1005100 electronics.smartphone · samsung · $140 |

## Shopper 523332617 — light shopper (3-9 products, 1 hidden)

**What the shopper did (visible, top 6):** electronics.video.tv · samsung · $369 (carted, 4 actions); electronics.smartphone · samsung · $128 (viewed, 1 actions)

Hits: paper LSH 1/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1004833 electronics.smartphone · samsung · $172 | 1004750 electronics.smartphone · samsung · $195 | 1801929 electronics.video.tv · samsung · $560 |
| 2 | — | 1004767 electronics.smartphone · samsung · $243 | 1801881 electronics.video.tv · samsung · $489 |
| 3 | — | 1004446 electronics.smartphone · samsung · $89 | 1801882 electronics.video.tv · samsung · $437 |
| 4 | — | 1801929 electronics.video.tv · samsung · $560 | 1801704 electronics.video.tv · samsung · $412 |
| 5 | — | 1004870 electronics.smartphone · samsung · $275 | 1801901 electronics.video.tv · samsung · $592 |
| 6 | — | ✅ 1004833 electronics.smartphone · samsung · $172 | 1801691 electronics.video.tv · samsung · $463 |
| 7 | — | 1004529 electronics.smartphone · samsung · $396 | 1801900 electronics.video.tv · samsung · $483 |
| 8 | — | 1004873 electronics.smartphone · samsung · $362 | 1801904 electronics.video.tv · samsung · $476 |
| 9 | — | 1004893 electronics.smartphone · nokia · $89 | 1802026 electronics.video.tv · samsung · $563 |
| 10 | — | 1004530 electronics.smartphone · samsung · $396 | 1801915 electronics.video.tv · samsung · $710 |
