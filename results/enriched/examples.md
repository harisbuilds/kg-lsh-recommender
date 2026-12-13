# Example recommendations

Products hidden from a test shopper (expected) next to what the paper's LSH and our method (LSH + KG scoring, B) recommend. ✅ = one of the expected products. These are the first test shoppers of the last repetition, not picked by hand.


## Shopper 558143151 — paper target (5 most-used products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · apple · $949 (viewed, 1 actions); electronics.audio.headphone · no brand · $337 (viewed, 1 actions); electronics.drone · dji · $1528 (viewed, 1 actions); electronics.drone · fly · $1273 (viewed, 1 actions); electronics.drone · dji · $1385 (viewed, 1 actions); electronics.drone · dji · $2442 (viewed, 1 actions)

Hits: paper LSH 1/5, ours 0/5

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1004833 electronics.smartphone · samsung · $172 | ✅ 1004833 electronics.smartphone · samsung · $172 | 21409662 electronics.clocks · tissot · $1483 |
| 2 | 1004838 electronics.smartphone · oppo · $179 | 1005100 electronics.smartphone · samsung · $140 | 5100337 electronics.clocks · apple · $318 |
| 3 | 1004856 electronics.smartphone · samsung · $128 | 1004402 electronics.smartphone · xiaomi · $179 | 5100566 electronics.clocks · apple · $453 |
| 4 | 9600124 electronics.drone · dji · $1612 | 1005098 electronics.smartphone · samsung · $140 | 5100572 electronics.clocks · apple · $431 |
| 5 | 21407023 electronics.clocks · tissot · $288 | 3200049 appliances.kitchen.meat_grinder · moulinex · $152 | 5100855 electronics.clocks · apple · $552 |

## Shopper 528076524 — paper target (5 most-used products hidden)

**What the shopper did (visible, top 6):** appliances.kitchen.grill · vitek · $41 (viewed, 1 actions); auto.tires · triangle · $49 (viewed, 1 actions); auto.tires · cordiant · $36 (viewed, 1 actions); auto.tires · viatti · $72 (viewed, 1 actions); auto.tires · triangle · $35 (viewed, 1 actions); auto.tires · tunga · $30 (viewed, 1 actions)

Hits: paper LSH 0/5, ours 0/5

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 5800616 electronics.audio.subwoofer · kicx · $19 | 3601089 appliances.kitchen.washer · artel · $84 | 12703015 auto.tires · cordiant · $43 |
| 2 | 12719633 auto.tires · kapsen · $60 | 12709558 auto.tires · no brand · $31 | 12703494 auto.tires · cordiant · $41 |
| 3 | 12719867 auto.tires · roadx · $56 | 12709707 auto.tires · cordiant · $33 | 12703498 auto.tires · cordiant · $41 |
| 4 | 12719956 auto.tires · kapsen · $34 | 3200173 appliances.kitchen.meat_grinder · no brand · $56 | 12703415 auto.tires · cordiant · $49 |
| 5 | 12719963 auto.tires · kapsen · $58 | 3601485 appliances.kitchen.washer · lg · $309 | 12711986 auto.tires · triangle · $40 |

## Shopper 545189497 — paper target (5 most-used products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · samsung · $172 (viewed, 2 actions); electronics.smartphone · samsung · $172 (viewed, 2 actions); electronics.smartphone · samsung · $224 (viewed, 2 actions); electronics.smartphone · samsung · $503 (viewed, 2 actions); electronics.smartphone · samsung · $140 (viewed, 2 actions); electronics.smartphone · samsung · $193 (viewed, 2 actions)

Hits: paper LSH 0/5, ours 2/5

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1003860 electronics.smartphone · samsung · $223 | 5100563 electronics.clocks · samsung · $258 | ✅ 1004836 electronics.smartphone · samsung · $230 |
| 2 | 1004750 electronics.smartphone · samsung · $195 | 1004209 electronics.smartphone · samsung · $88 | ✅ 1004750 electronics.smartphone · samsung · $195 |
| 3 | 1004836 electronics.smartphone · samsung · $230 | 1002524 electronics.smartphone · apple · $531 | 1004872 electronics.smartphone · samsung · $274 |
| 4 | 1801766 electronics.video.tv · artel · $147 | 5100874 electronics.clocks · samsung · $309 | 1004766 electronics.smartphone · samsung · $243 |
| 5 | 1801940 electronics.video.tv · haier · $232 | 1002633 electronics.smartphone · apple · $358 | 1004863 electronics.smartphone · samsung · $170 |

## Shopper 514487077 — paper target (5 most-used products hidden)

**What the shopper did (visible, top 6):** electronics.clocks · tissot · $227 (viewed, 3 actions); electronics.clocks · tissot · $649 (viewed, 3 actions); electronics.clocks · tissot · $319 (viewed, 3 actions); electronics.clocks · tissot · $360 (viewed, 3 actions); appliances.kitchen.blender · redmond · $51 (viewed, 2 actions); appliances.kitchen.washer · bosch · $386 (viewed, 2 actions)

Hits: paper LSH 1/5, ours 0/5

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1002524 electronics.smartphone · apple · $531 | 5100376 electronics.clocks · xiaomi · $67 | 5100337 electronics.clocks · apple · $318 |
| 2 | 1003304 electronics.smartphone · apple · $591 | 1004795 electronics.smartphone · xiaomi · $219 | 21407130 electronics.clocks · tissot · $1822 |
| 3 | 21406670 electronics.clocks · tissot · $268 | 21408554 electronics.clocks · armani · $305 | 5100577 electronics.clocks · samsung · $291 |
| 4 | 21407023 electronics.clocks · tissot · $288 | ✅ 1002524 electronics.smartphone · apple · $531 | 21407206 electronics.clocks · tissot · $716 |
| 5 | 21410490 electronics.clocks · tissot · $494 | 1004258 electronics.smartphone · apple · $732 | 21406698 electronics.clocks · tissot · $345 |

## Shopper 549611594 — paper target (5 most-used products hidden)

**What the shopper did (visible, top 6):** apparel.jeans · no brand · $48 (viewed, 1 actions); apparel.jeans · no brand · $46 (viewed, 1 actions); apparel.jeans · no brand · $46 (viewed, 1 actions); apparel.jeans · no brand · $32 (viewed, 1 actions); apparel.costume · jordan · $149 (viewed, 1 actions)

Hits: paper LSH 0/5, ours 0/5

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1002524 electronics.smartphone · apple · $531 | 27900030 sport.trainer · tuka · $23 | 44300077 apparel.jeans · no brand · $53 |
| 2 | 1004209 electronics.smartphone · samsung · $88 | 12719179 auto.tires · yokohama · $144 | 44300073 apparel.jeans · no brand · $48 |
| 3 | 1004249 electronics.smartphone · apple · $722 | 26013714 books.printed_books · no brand · $24 | 44400008 apparel.jeans · no brand · $41 |
| 4 | 1004767 electronics.smartphone · samsung · $243 | 1005105 electronics.smartphone · apple · $1349 | 44400003 apparel.jeans · no brand · $46 |
| 5 | 28719634 apparel.shoes.keds · fassen · $45 | 12702892 auto.tires · bridgestone · $214 | 44400028 apparel.jeans · no brand · $52 |

## Shopper 558143151 — intent target (carted/bought products hidden)

**What the shopper did (visible, top 6):** electronics.clocks · tissot · $288 (viewed, 4 actions); electronics.drone · dji · $1612 (viewed, 2 actions); electronics.smartphone · samsung · $172 (viewed, 1 actions); electronics.smartphone · samsung · $128 (viewed, 1 actions); electronics.smartphone · apple · $949 (viewed, 1 actions); electronics.audio.headphone · no brand · $337 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1004838 electronics.smartphone · oppo · $179 | 1005116 electronics.smartphone · apple · $1014 | 5100337 electronics.clocks · apple · $318 |
| 2 | — | 1005100 electronics.smartphone · samsung · $140 | 21409662 electronics.clocks · tissot · $1483 |
| 3 | — | 1004402 electronics.smartphone · xiaomi · $179 | 5100577 electronics.clocks · samsung · $291 |
| 4 | — | 1005098 electronics.smartphone · samsung · $140 | 5100566 electronics.clocks · apple · $453 |
| 5 | — | 3200049 appliances.kitchen.meat_grinder · moulinex · $152 | 5100564 electronics.clocks · samsung · $258 |

## Shopper 549611594 — intent target (carted/bought products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · apple · $531 (viewed, 1 actions); electronics.smartphone · apple · $722 (viewed, 1 actions); electronics.smartphone · samsung · $243 (viewed, 1 actions); apparel.jeans · no brand · $48 (viewed, 1 actions); apparel.jeans · no brand · $46 (viewed, 1 actions); apparel.jeans · no brand · $46 (viewed, 1 actions)

Hits: paper LSH 0/2, ours 0/2

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1004209 electronics.smartphone · samsung · $88 | 1002633 electronics.smartphone · apple · $358 | 1002633 electronics.smartphone · apple · $358 |
| 2 | 28719634 apparel.shoes.keds · fassen · $45 | 1004739 electronics.smartphone · xiaomi · $203 | 1005105 electronics.smartphone · apple · $1349 |
| 3 | — | 4802401 electronics.audio.headphone · samsung · $43 | 1005115 electronics.smartphone · apple · $949 |
| 4 | — | 55000008 apparel.costume · nike · $112 | 1002544 electronics.smartphone · apple · $458 |
| 5 | — | 1002544 electronics.smartphone · apple · $458 | 1005135 electronics.smartphone · apple · $1665 |

## Shopper 551288614 — intent target (carted/bought products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · samsung · $275 (bought, 3 actions); electronics.smartphone · samsung · $412 (viewed, 8 actions); apparel.shoes · no brand · $100 (viewed, 2 actions); electronics.smartphone · samsung · $371 (viewed, 1 actions); electronics.smartphone · samsung · $243 (viewed, 1 actions); electronics.smartphone · samsung · $362 (viewed, 1 actions)

Hits: paper LSH 0/5, ours 0/5

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1004749 electronics.smartphone · samsung · $193 | 1004767 electronics.smartphone · samsung · $243 | 1004767 electronics.smartphone · samsung · $243 |
| 2 | 1004768 electronics.smartphone · samsung · $243 | 1004741 electronics.smartphone · xiaomi · $190 | 1004833 electronics.smartphone · samsung · $172 |
| 3 | 1004834 electronics.smartphone · samsung · $172 | 1005161 electronics.smartphone · xiaomi · $212 | 1004836 electronics.smartphone · samsung · $230 |
| 4 | 1004857 electronics.smartphone · samsung · $128 | 1004856 electronics.smartphone · samsung · $128 | 1004750 electronics.smartphone · samsung · $195 |
| 5 | 1005099 electronics.smartphone · samsung · $140 | 1004872 electronics.smartphone · samsung · $274 | 1005100 electronics.smartphone · samsung · $140 |

## Shopper 512719128 — intent target (carted/bought products hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · apple · $458 (viewed, 4 actions); electronics.smartphone · apple · $466 (viewed, 2 actions); electronics.smartphone · apple · $466 (viewed, 2 actions); electronics.smartphone · apple · $358 (viewed, 2 actions); electronics.smartphone · apple · $591 (viewed, 2 actions); electronics.smartphone · apple · $720 (viewed, 2 actions)

Hits: paper LSH 3/4, ours 3/4

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1002524 electronics.smartphone · apple · $531 | ✅ 1002532 electronics.smartphone · apple · $533 | 1005115 electronics.smartphone · apple · $949 |
| 2 | 1002532 electronics.smartphone · apple · $533 | ✅ 1002524 electronics.smartphone · apple · $531 | ✅ 1002524 electronics.smartphone · apple · $531 |
| 3 | 1003306 electronics.smartphone · apple · $578 | 1004249 electronics.smartphone · apple · $722 | ✅ 1002532 electronics.smartphone · apple · $533 |
| 4 | 1004258 electronics.smartphone · apple · $732 | ✅ 1004258 electronics.smartphone · apple · $732 | ✅ 1003306 electronics.smartphone · apple · $578 |
| 5 | — | 1002542 electronics.smartphone · apple · $487 | 1004249 electronics.smartphone · apple · $722 |

## Shopper 541364653 — intent target (carted/bought products hidden)

**What the shopper did (visible, top 6):** electronics.tablet · huion · $213 (viewed, 8 actions); electronics.tablet · samsung · $515 (viewed, 6 actions); electronics.tablet · huion · $272 (viewed, 4 actions); electronics.tablet · wacom · $283 (viewed, 3 actions); electronics.tablet · wacom · $118 (viewed, 2 actions); electronics.tablet · huion · $147 (viewed, 2 actions)

Hits: paper LSH 0/2, ours 0/2

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 18500023 electronics.tablet · wacom · $153 | 18500031 electronics.tablet · huion · $60 | 1201504 electronics.tablet · samsung · $154 |
| 2 | 18500059 electronics.tablet · huion · $661 | 18500076 electronics.tablet · huion · $112 | 1201465 electronics.tablet · samsung · $235 |
| 3 | — | 14300049 electronics.audio.music_tools.piano · yamaha · $491 | 1201297 electronics.tablet · apple · $386 |
| 4 | — | 18500003 electronics.tablet · trust · $77 | 1200620 electronics.tablet · samsung · $128 |
| 5 | — | 10200100 kids.dolls · no brand · $27 | 18500031 electronics.tablet · huion · $60 |

## Shopper 552652845 — light shopper (3-9 products, 1 hidden)

**What the shopper did (visible, top 6):** furniture.floor.rug · no brand · $282 (viewed, 1 actions); furniture.floor.rug · no brand · $87 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 25700156 furniture.bathroom.cabinet · brw · $38 | 28101497 furniture.floor.rug · erdenet · $252 | 28101002 furniture.floor.rug · no brand · $99 |
| 2 | — | 28101535 furniture.floor.rug · erkaplan · $212 | 28100856 furniture.floor.rug · moldabela · $176 |
| 3 | — | 28715827 apparel.shoes · no brand · $63 | 28101524 furniture.floor.rug · kartal · $235 |
| 4 | — | 12709169 auto.tires · michelin · $68 | 28100000 furniture.floor.rug · no brand · $60 |
| 5 | — | 28100917 furniture.floor.rug · no brand · $526 | 28100905 furniture.floor.rug · no brand · $225 |

## Shopper 563714829 — light shopper (3-9 products, 1 hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · samsung · $243 (viewed, 1 actions); electronics.smartphone · samsung · $128 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1004565 electronics.smartphone · huawei · $165 | 1004750 electronics.smartphone · samsung · $195 | 1004836 electronics.smartphone · samsung · $230 |
| 2 | — | 1004833 electronics.smartphone · samsung · $172 | 1004833 electronics.smartphone · samsung · $172 |
| 3 | — | 1004836 electronics.smartphone · samsung · $230 | 1005100 electronics.smartphone · samsung · $140 |
| 4 | — | 1005100 electronics.smartphone · samsung · $140 | 1004750 electronics.smartphone · samsung · $195 |
| 5 | — | 1003549 electronics.smartphone · samsung · $412 | 1004433 electronics.smartphone · samsung · $314 |

## Shopper 559394294 — light shopper (3-9 products, 1 hidden)

**What the shopper did (visible, top 6):** electronics.smartphone · xiaomi · $135 (viewed, 1 actions); electronics.smartphone · xiaomi · $212 (viewed, 1 actions)

Hits: paper LSH 1/1, ours 1/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1004739 electronics.smartphone · xiaomi · $203 | ✅ 1004739 electronics.smartphone · xiaomi · $203 | ✅ 1004739 electronics.smartphone · xiaomi · $203 |
| 2 | — | 1004776 electronics.smartphone · xiaomi · $187 | 1005160 electronics.smartphone · xiaomi · $212 |
| 3 | — | 1005160 electronics.smartphone · xiaomi · $212 | 1004741 electronics.smartphone · xiaomi · $190 |
| 4 | — | 1004794 electronics.smartphone · xiaomi · $219 | 1004794 electronics.smartphone · xiaomi · $219 |
| 5 | — | 1004038 electronics.smartphone · xiaomi · $154 | 1004776 electronics.smartphone · xiaomi · $187 |

## Shopper 550316293 — light shopper (3-9 products, 1 hidden)

**What the shopper did (visible, top 6):** appliances.kitchen.washer · indesit · $217 (viewed, 2 actions); electronics.smartphone · apple · $1349 (viewed, 1 actions); appliances.kitchen.washer · indesit · $267 (viewed, 1 actions); appliances.kitchen.kettle · redmond · $32 (viewed, 1 actions); appliances.kitchen.kettle · tefal · $46 (viewed, 1 actions)

Hits: paper LSH 0/1, ours 0/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 1005115 electronics.smartphone · apple · $949 | 1004858 electronics.smartphone · samsung · $132 | 3601479 appliances.kitchen.washer · indesit · $188 |
| 2 | — | 1004839 electronics.smartphone · oppo · $179 | 3600163 appliances.kitchen.washer · indesit · $177 |
| 3 | — | 6300198 appliances.kitchen.kettle · redmond · $31 | 3600990 appliances.kitchen.washer · indesit · $208 |
| 4 | — | 6301823 appliances.kitchen.kettle · redmond · $51 | 3600165 appliances.kitchen.washer · indesit · $173 |
| 5 | — | 3800979 appliances.iron · tefal · $57 | 3600452 appliances.kitchen.washer · indesit · $206 |

## Shopper 559761523 — light shopper (3-9 products, 1 hidden)

**What the shopper did (visible, top 6):** appliances.kitchen.washer · lg · $390 (viewed, 2 actions); appliances.kitchen.washer · indesit · $177 (viewed, 1 actions); appliances.kitchen.washer · lg · $406 (viewed, 1 actions); appliances.kitchen.washer · lg · $464 (viewed, 1 actions); appliances.kitchen.washer · lg · $386 (viewed, 1 actions); appliances.kitchen.washer · lg · $795 (viewed, 1 actions)

Hits: paper LSH 1/1, ours 1/1

| # | Expected (hidden) | Paper LSH | Ours: LSH + KG scoring (B) β=3 |
|---|---|---|---|
| 1 | 3601485 appliances.kitchen.washer · lg · $309 | 3601055 appliances.kitchen.washer · lg · $420 | ✅ 3601485 appliances.kitchen.washer · lg · $309 |
| 2 | — | 3600666 appliances.kitchen.washer · samsung · $322 | 3601055 appliances.kitchen.washer · lg · $420 |
| 3 | — | ✅ 3601485 appliances.kitchen.washer · lg · $309 | 3601244 appliances.kitchen.washer · lg · $368 |
| 4 | — | 3601531 appliances.kitchen.washer · lg · $492 | 3601241 appliances.kitchen.washer · lg · $376 |
| 5 | — | 2700609 appliances.kitchen.refrigerators · indesit · $305 | 3601421 appliances.kitchen.washer · lg · $399 |
