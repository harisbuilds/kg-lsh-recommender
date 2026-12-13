# Example recommendations

Products hidden from a test shopper (expected) next to what the paper's LSH and our method (LSH + KG scoring, B) recommend. ✅ = one of the expected products. These are the first test shoppers of the last repetition, not picked by hand.


## Shopper 523909974 — paper target (5 most-used products hidden)

**What the shopper did (visible, top 6):** construction.tools.pump · forza · $148 (viewed, 2 actions); construction.tools.pump · magnetta · $66 (viewed, 1 actions); construction.tools.pump · huter · $91 (viewed, 1 actions); construction.tools.pump · hyundai · $76 (viewed, 1 actions); construction.tools.pump · no brand · $427 (viewed, 1 actions); apparel.shoes · nike · $86 (viewed, 1 actions)

Hits: paper LSH 0/5, ours 0/5

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 27700704 construction.tools.pump · firman · $221 | 43000005 construction.tools.pump · intex · $9 | 27700660 construction.tools.pump · no brand · $99 |
| 2 | 27701101 construction.tools.pump · senci · $354 | 30000202 construction.tools.welding · fubag · $131 | 27700695 construction.tools.pump · no brand · $143 |
| 3 | 27701172 construction.tools.pump · magnetta · $115 | 1005160 electronics.smartphone · xiaomi · $212 | 27700699 construction.tools.pump · no brand · $67 |
| 4 | 27701195 construction.tools.pump · firman · $222 | 5701246 auto.accessories.player · no brand · $24 | 27700714 construction.tools.pump · magnetta · $105 |
| 5 | 27701197 construction.tools.pump · forza · $188 | 17800028 computers.desktop · dxracer · $282 | 27700044 construction.tools.pump · no brand · $48 |

## Shopper 521563052 — paper target (5 most-used products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · apple · $722 (viewed, 2 actions); appliances.personal.hair_cutter · vitek · $27 (viewed, 2 actions); appliances.personal.scales · scarlett · $13 (viewed, 2 actions); appliances.personal.scales · elenberg · $12 (viewed, 2 actions); appliances.personal.scales · polaris · $21 (viewed, 2 actions); appliances.personal.scales · bene · $11 (viewed, 2 actions)

Hits: paper LSH 0/5, ours 1/5

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 10900306 appliances.kitchen.mixer · elenberg · $13 | 1801766 electronics.video.tv · artel · $147 | 11200192 appliances.personal.scales · xiaomi · $45 |
| 2 | 11200001 appliances.personal.scales · vitek · $15 | 1004565 electronics.smartphone · huawei · $165 | ✅ 11200239 appliances.personal.scales · elenberg · $8 |
| 3 | 11200189 appliances.personal.scales · tefal · $26 | 1306650 computers.notebook · acer · $438 | 11200505 appliances.personal.scales · xiaomi · $20 |
| 4 | 11200239 appliances.personal.scales · elenberg · $8 | 3100917 appliances.kitchen.blender · redmond · $59 | 11200402 appliances.personal.scales · elenberg · $10 |
| 5 | 11200364 appliances.personal.scales · elenberg · $13 | 4803977 electronics.audio.headphone · samsung · $107 | 11100226 appliances.personal.scales · scarlett · $10 |

## Shopper 555039163 — paper target (5 most-used products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · huawei · $128 (viewed, 1 actions); electronics.smartphone · apple · $718 (viewed, 1 actions); electronics.smartphone · huawei · $540 (viewed, 1 actions); electronics.smartphone · meizu · $69 (viewed, 1 actions); electronics.smartphone · huawei · $109 (viewed, 1 actions); electronics.smartphone · huawei · $107 (viewed, 1 actions)

Hits: paper LSH 1/5, ours 1/5

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1002544 electronics.smartphone · apple · $458 | 1004565 electronics.smartphone · huawei · $165 | 1004720 electronics.smartphone · huawei · $126 |
| 2 | 1003195 electronics.smartphone · huawei · $124 | ✅ 1004856 electronics.smartphone · samsung · $128 | 1005017 electronics.smartphone · huawei · $91 |
| 3 | 1004237 electronics.smartphone · apple · $1091 | 1002974 electronics.smartphone · huawei · $149 | 1004748 electronics.smartphone · huawei · $127 |
| 4 | 1004767 electronics.smartphone · samsung · $243 | 1004785 electronics.smartphone · huawei · $266 | ✅ 1004856 electronics.smartphone · samsung · $128 |
| 5 | 1004856 electronics.smartphone · samsung · $128 | 1002987 electronics.smartphone · xiaomi · $203 | 1004905 electronics.smartphone · huawei · $107 |

## Shopper 514626940 — paper target (5 most-used products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · oppo · $885 (viewed, 1 actions); electronics.smartphone · huawei · $245 (viewed, 1 actions); electronics.smartphone · samsung · $549 (viewed, 1 actions); electronics.smartphone · oppo · $386 (viewed, 1 actions); electronics.smartphone · xiaomi · $431 (viewed, 1 actions); electronics.smartphone · samsung · $1029 (viewed, 1 actions)

Hits: paper LSH 0/5, ours 0/5

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1003726 electronics.smartphone · sony · $128 | 6800658 computers.components.hdd · kingston · $40 | 1005014 electronics.smartphone · samsung · $503 |
| 2 | 1003756 electronics.smartphone · nokia · $72 | 1004785 electronics.smartphone · huawei · $266 | 1004873 electronics.smartphone · samsung · $362 |
| 3 | 1004877 electronics.smartphone · xiaomi · $85 | 41900000 appliances.environment.vacuum · no brand · $36 | 1004659 electronics.smartphone · samsung · $717 |
| 4 | 1004932 electronics.smartphone · vivo · $437 | 46800028 appliances.kitchen.refrigerators · coolfort · $77 | 1005115 electronics.smartphone · apple · $949 |
| 5 | 1004950 electronics.smartphone · oneplus · $875 | 46800030 appliances.kitchen.refrigerators · coolfort · $64 | 1005072 electronics.smartphone · samsung · $990 |

## Shopper 522118482 — paper target (5 most-used products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · xiaomi · $112 (viewed, 3 actions); electronics.smartphone · xiaomi · $154 (viewed, 2 actions); electronics.smartphone · samsung · $275 (viewed, 2 actions); electronics.smartphone · xiaomi · $94 (viewed, 2 actions); electronics.smartphone · xiaomi · $203 (viewed, 1 actions); electronics.smartphone · xiaomi · $190 (viewed, 1 actions)

Hits: paper LSH 2/5, ours 1/5

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1004777 electronics.smartphone · xiaomi · $135 | 1004785 electronics.smartphone · huawei · $266 | 1005160 electronics.smartphone · xiaomi · $212 |
| 2 | 1004838 electronics.smartphone · oppo · $179 | ✅ 1004838 electronics.smartphone · oppo · $179 | 1004833 electronics.smartphone · samsung · $172 |
| 3 | 1004856 electronics.smartphone · samsung · $128 | 1005160 electronics.smartphone · xiaomi · $212 | 1004776 electronics.smartphone · xiaomi · $187 |
| 4 | 1004873 electronics.smartphone · samsung · $362 | 1005159 electronics.smartphone · xiaomi · $212 | 1005159 electronics.smartphone · xiaomi · $212 |
| 5 | 1005203 electronics.smartphone · xiaomi · $112 | ✅ 1004856 electronics.smartphone · samsung · $128 | ✅ 1004777 electronics.smartphone · xiaomi · $135 |

## Shopper 523909974 — intent target (carted/bought products hidden)

**What the shopper did (visible, top 6):** construction.tools.pump · forza · $188 (viewed, 6 actions); construction.tools.pump · firman · $221 (viewed, 5 actions); construction.tools.pump · senci · $354 (viewed, 2 actions); construction.tools.pump · firman · $222 (viewed, 2 actions); construction.tools.pump · forza · $148 (viewed, 2 actions); construction.tools.pump · magnetta · $66 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 27701172 construction.tools.pump · magnetta · $115 | 27701193 construction.tools.pump · magnetta · $437 | 27700660 construction.tools.pump · no brand · $99 |
| 2 | — | 27701104 construction.tools.pump · senci · $264 | 27700699 construction.tools.pump · no brand · $67 |
| 3 | — | 27701103 construction.tools.pump · senci · $431 | 27700695 construction.tools.pump · no brand · $143 |
| 4 | — | 27700731 construction.tools.pump · huter · $246 | 27700140 construction.tools.pump · no brand · $34 |
| 5 | — | 27701196 construction.tools.pump · tarlan · $384 | 27700137 construction.tools.pump · no brand · $36 |

## Shopper 555039163 — intent target (carted/bought products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · apple · $458 (viewed, 2 actions); electronics.smartphone · apple · $1091 (viewed, 2 actions); electronics.smartphone · samsung · $243 (viewed, 2 actions); electronics.smartphone · huawei · $124 (viewed, 1 actions); electronics.smartphone · huawei · $128 (viewed, 1 actions); electronics.smartphone · apple · $718 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1004856 electronics.smartphone · samsung · $128 | 1004833 electronics.smartphone · samsung · $172 | 1005115 electronics.smartphone · apple · $949 |
| 2 | — | 1004720 electronics.smartphone · huawei · $126 | 1004720 electronics.smartphone · huawei · $126 |
| 3 | — | 1004990 electronics.smartphone · oppo · $257 | 1005105 electronics.smartphone · apple · $1349 |
| 4 | — | 1004709 electronics.smartphone · huawei · $149 | 1004249 electronics.smartphone · apple · $722 |
| 5 | — | 1005007 electronics.smartphone · xiaomi · $95 | 1005135 electronics.smartphone · apple · $1665 |

## Shopper 522118482 — intent target (carted/bought products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · samsung · $362 (viewed, 6 actions); electronics.smartphone · xiaomi · $135 (viewed, 5 actions); electronics.smartphone · oppo · $179 (viewed, 4 actions); electronics.smartphone · samsung · $128 (viewed, 4 actions); electronics.smartphone · xiaomi · $112 (viewed, 3 actions); electronics.smartphone · xiaomi · $154 (viewed, 2 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1005203 electronics.smartphone · xiaomi · $112 | 1004709 electronics.smartphone · huawei · $149 | 1004836 electronics.smartphone · samsung · $230 |
| 2 | — | 1004565 electronics.smartphone · huawei · $165 | 1004788 electronics.smartphone · xiaomi · $139 |
| 3 | — | 1004720 electronics.smartphone · huawei · $126 | 1005160 electronics.smartphone · xiaomi · $212 |
| 4 | — | 1004321 electronics.smartphone · huawei · $322 | 1004833 electronics.smartphone · samsung · $172 |
| 5 | — | 1004785 electronics.smartphone · huawei · $266 | 1005239 electronics.smartphone · xiaomi · $281 |

## Shopper 558735972 — intent target (carted/bought products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · honor · $143 (viewed, 2 actions); electronics.smartphone · huawei · $126 (viewed, 2 actions); electronics.smartphone · samsung · $415 (viewed, 1 actions); electronics.smartphone · sony · $232 (viewed, 1 actions); electronics.smartphone · huawei · $307 (viewed, 1 actions); electronics.smartphone · huawei · $152 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1004805 electronics.smartphone · xiaomi · $167 | 1004904 electronics.smartphone · huawei · $107 | 1004739 electronics.smartphone · xiaomi · $203 |
| 2 | — | 12202338 sport.bicycle · torrent · $116 | 1004565 electronics.smartphone · huawei · $165 |
| 3 | — | 1005001 electronics.smartphone · huawei · $92 | 1004785 electronics.smartphone · huawei · $266 |
| 4 | — | 1004855 electronics.smartphone · xiaomi · $128 | 1004856 electronics.smartphone · samsung · $128 |
| 5 | — | 1005100 electronics.smartphone · samsung · $140 | 1004870 electronics.smartphone · samsung · $275 |

## Shopper 561364538 — intent target (carted/bought products hidden)

**What the shopper did (visible, top 6):** computers.notebook · dell · $1911 (viewed, 4 actions); electronics.video.projector · optoma · $530 (viewed, 3 actions); computers.notebook · dell · $1669 (viewed, 2 actions); electronics.video.tv · samsung · $282 (viewed, 2 actions); computers.ebooks · amazon · $126 (viewed, 2 actions); furniture.bedroom.bed · no brand · $28 (viewed, 2 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1005116 electronics.smartphone · apple · $1014 | 2100099 electronics.video.tv · lg · $324 | 1801766 electronics.video.tv · artel · $147 |
| 2 | — | 9900137 electronics.video.projector · viewsonic · $448 | 1304409 computers.notebook · apple · $1403 |
| 3 | — | 9900148 electronics.video.projector · epson · $438 | 1801689 electronics.video.tv · samsung · $262 |
| 4 | — | 1004785 electronics.smartphone · huawei · $266 | 1305215 computers.notebook · apple · $1210 |
| 5 | — | 4804056 electronics.audio.headphone · apple · $161 | 1307054 computers.notebook · apple · $1326 |

## Shopper 555340659 — light shopper (3-9 products, 1 hidden)

**What the shopper did (visible, top 6):** electronics.video.tv · lg · $682 (viewed, 1 actions); electronics.video.tv · lg · $2445 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1801766 electronics.video.tv · artel · $147 | 1802026 electronics.video.tv · samsung · $563 | 1801555 electronics.video.tv · lg · $459 |
| 2 | — | 1801699 electronics.video.tv · haier · $180 | 1801623 electronics.video.tv · lg · $386 |
| 3 | — | 1801995 electronics.video.tv · haier · $180 | 1801539 electronics.video.tv · lg · $407 |
| 4 | — | 1801612 electronics.video.tv · lg · $1385 | 1801712 electronics.video.tv · lg · $382 |
| 5 | — | 1801971 electronics.video.tv · lg · $592 | 1801612 electronics.video.tv · lg · $1385 |

## Shopper 560366173 — light shopper (3-9 products, 1 hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · xiaomi · $306 (viewed, 2 actions); electronics.smartphone · apple · $1174 (viewed, 1 actions); electronics.smartphone · xiaomi · $190 (viewed, 1 actions); electronics.smartphone · xiaomi · $219 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1004837 electronics.smartphone · xiaomi · $335 | 1005160 electronics.smartphone · xiaomi · $212 | 1004739 electronics.smartphone · xiaomi · $203 |
| 2 | — | 1005239 electronics.smartphone · xiaomi · $281 | 1005160 electronics.smartphone · xiaomi · $212 |
| 3 | — | 1005159 electronics.smartphone · xiaomi · $212 | 1005239 electronics.smartphone · xiaomi · $281 |
| 4 | — | 1004739 electronics.smartphone · xiaomi · $203 | 1005159 electronics.smartphone · xiaomi · $212 |
| 5 | — | 1004788 electronics.smartphone · xiaomi · $139 | 1004794 electronics.smartphone · xiaomi · $219 |

## Shopper 554370740 — light shopper (3-9 products, 1 hidden)

**What the shopper did (visible, top 6):** electronics.clocks · xiaomi · $23 (viewed, 2 actions); electronics.smartphone · samsung · $243 (viewed, 1 actions); electronics.smartphone · samsung · $128 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1004873 electronics.smartphone · samsung · $362 | 1004750 electronics.smartphone · samsung · $195 | 1005100 electronics.smartphone · samsung · $140 |
| 2 | — | 1004833 electronics.smartphone · samsung · $172 | 1004836 electronics.smartphone · samsung · $230 |
| 3 | — | 1005100 electronics.smartphone · samsung · $140 | 1004833 electronics.smartphone · samsung · $172 |
| 4 | — | 1004317 electronics.smartphone · meizu · $159 | 1004750 electronics.smartphone · samsung · $195 |
| 5 | — | 1004756 electronics.smartphone · meizu · $87 | 1004870 electronics.smartphone · samsung · $275 |

## Shopper 527775975 — light shopper (3-9 products, 1 hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · xiaomi · $203 (viewed, 1 actions); electronics.smartphone · xiaomi · $190 (viewed, 1 actions); electronics.smartphone · samsung · $195 (viewed, 1 actions); electronics.smartphone · xiaomi · $167 (viewed, 1 actions); electronics.smartphone · samsung · $275 (viewed, 1 actions); electronics.smartphone · xiaomi · $212 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1004565 electronics.smartphone · huawei · $165 | 1005160 electronics.smartphone · xiaomi · $212 | 1005160 electronics.smartphone · xiaomi · $212 |
| 2 | — | 1004767 electronics.smartphone · samsung · $243 | 1004767 electronics.smartphone · samsung · $243 |
| 3 | — | 1005031 electronics.smartphone · xiaomi · $181 | 1004777 electronics.smartphone · xiaomi · $135 |
| 4 | — | 1005217 electronics.smartphone · xiaomi · $151 | 1004833 electronics.smartphone · samsung · $172 |
| 5 | — | 1004836 electronics.smartphone · samsung · $230 | 1005159 electronics.smartphone · xiaomi · $212 |

## Shopper 523332617 — light shopper (3-9 products, 1 hidden)

**What the shopper did (visible, top 6):** electronics.video.tv · samsung · $369 (carted, 4 actions); electronics.smartphone · samsung · $128 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1004833 electronics.smartphone · samsung · $172 | 1004750 electronics.smartphone · samsung · $195 | 1801881 electronics.video.tv · samsung · $489 |
| 2 | — | 1004785 electronics.smartphone · huawei · $266 | 1801882 electronics.video.tv · samsung · $437 |
| 3 | — | 1004858 electronics.smartphone · samsung · $132 | 1801929 electronics.video.tv · samsung · $560 |
| 4 | — | 1004446 electronics.smartphone · samsung · $89 | 1801849 electronics.video.tv · samsung · $617 |
| 5 | — | 1004767 electronics.smartphone · samsung · $243 | 1801704 electronics.video.tv · samsung · $412 |
