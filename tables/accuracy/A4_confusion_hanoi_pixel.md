# A4. Hanoi: confusion matrices of the six configurations, pixel-based

Rows = reference, columns = predicted; pooled out-of-fold predictions of the five test folds; pixel counts.

Source: scripts/07_run_configs.py → confusion_config<k>.csv (pixel); scripts/10_report.py → confusion_polygon_config<k>.csv (polygon), results/<city>/extra/. Manuscript: 4.5; Sect. 5 (in revision).

Exact values: [A4_confusion_hanoi_pixel.csv](A4_confusion_hanoi_pixel.csv).

## Config 0: UCPs only

| reference \ predicted   |    3 |   4 |   5 |    6 |    8 |    B |   D |   E |   F |    G |
|:------------------------|-----:|----:|----:|-----:|-----:|-----:|----:|----:|----:|-----:|
| 3 Compact low-rise      | 4481 |  10 | 441 |  473 |  444 |    1 |   0 | 139 |   0 |    0 |
| 4 Open high-rise        |   35 | 992 | 163 |   58 |   46 |   16 |   6 |  33 |   6 |    3 |
| 5 Open mid-rise         |  187 | 158 | 918 |  176 |  224 |    4 |   0 |  50 |   1 |    1 |
| 6 Open low-rise         |  247 |  27 | 349 | 1294 |  107 |   14 |   2 |  17 |   1 |    0 |
| 8 Large low-rise        |  531 |  81 | 480 |  352 | 2413 |   32 |  20 | 370 |  24 |    4 |
| B Scattered trees       |    0 |   2 |   1 |   18 |    0 | 1424 | 165 |   2 | 126 |    0 |
| D Low plants            |    0 |   6 |   0 |   20 |    0 |  390 | 622 |   0 | 686 |    9 |
| E Bare rock or paved    |    0 |  17 |   8 |   14 |   31 |    3 |   7 | 716 |   4 |    3 |
| F Bare soil or sand     |    0 |   0 |   0 |    4 |    1 |  149 | 954 |   5 | 791 |   87 |
| G Water                 |    0 |   0 |   0 |    0 |    0 |   14 |  58 |   0 | 254 | 7024 |

## Config 1: S2 single date + S1 + UCPs

| reference \ predicted   |    3 |    4 |    5 |    6 |    8 |    B |    D |   E |    F |    G |
|:------------------------|-----:|-----:|-----:|-----:|-----:|-----:|-----:|----:|-----:|-----:|
| 3 Compact low-rise      | 5369 |    7 |  108 |  380 |   89 |    1 |    0 |  35 |    0 |    0 |
| 4 Open high-rise        |    9 | 1018 |  203 |    9 |   56 |   12 |   15 |  31 |    5 |    0 |
| 5 Open mid-rise         |   97 |  221 | 1189 |   47 |  116 |   13 |    3 |  33 |    0 |    0 |
| 6 Open low-rise         |  280 |    3 |  130 | 1585 |   30 |   19 |    8 |   3 |    0 |    0 |
| 8 Large low-rise        |  164 |   27 |  249 |  131 | 3437 |   24 |   39 | 236 |    0 |    0 |
| B Scattered trees       |    0 |    2 |   10 |    7 |   14 | 1415 |  213 |   0 |   75 |    2 |
| D Low plants            |    0 |    0 |    3 |    3 |    0 |  247 | 1279 |   0 |  196 |    5 |
| E Bare rock or paved    |    1 |   14 |   11 |    1 |   31 |    0 |    1 | 730 |   14 |    0 |
| F Bare soil or sand     |    0 |    0 |    0 |    1 |    2 |   34 |  148 |  14 | 1792 |    0 |
| G Water                 |    0 |    0 |    0 |    0 |    0 |    0 |    0 |   0 |    1 | 7349 |

## Config 2: S2 median + IQR + S1 + UCPs

| reference \ predicted   |    3 |    4 |    5 |    6 |    8 |    B |   D |   E |    F |    G |
|:------------------------|-----:|-----:|-----:|-----:|-----:|-----:|----:|----:|-----:|-----:|
| 3 Compact low-rise      | 5453 |   13 |  105 |  330 |   74 |    1 |   0 |  13 |    0 |    0 |
| 4 Open high-rise        |    9 | 1007 |  228 |   18 |   45 |    6 |   7 |  25 |   12 |    1 |
| 5 Open mid-rise         |  128 |  206 | 1156 |   51 |  128 |   10 |   3 |  36 |    1 |    0 |
| 6 Open low-rise         |  334 |    2 |  144 | 1516 |   28 |   25 |   6 |   3 |    0 |    0 |
| 8 Large low-rise        |  175 |   24 |  204 |  101 | 3548 |   16 |  36 | 203 |    0 |    0 |
| B Scattered trees       |    0 |    0 |    4 |   12 |   15 | 1426 | 192 |   2 |   85 |    2 |
| D Low plants            |    0 |    0 |    2 |    2 |    0 |  329 | 669 |   0 |  728 |    3 |
| E Bare rock or paved    |    0 |   11 |    7 |    2 |   61 |    1 |   0 | 707 |   14 |    0 |
| F Bare soil or sand     |    0 |    0 |    0 |    1 |    3 |   21 | 435 |  24 | 1507 |    0 |
| G Water                 |    0 |    0 |    0 |    0 |    0 |    0 |   1 |   0 |    2 | 7347 |

## Config 3: PRISMA + S1 + UCPs

| reference \ predicted   |    3 |    4 |    5 |    6 |    8 |    B |    D |   E |    F |    G |
|:------------------------|-----:|-----:|-----:|-----:|-----:|-----:|-----:|----:|-----:|-----:|
| 3 Compact low-rise      | 5668 |    5 |   28 |  244 |   19 |    0 |    0 |  25 |    0 |    0 |
| 4 Open high-rise        |   16 | 1035 |  201 |   14 |   55 |    8 |    0 |  25 |    0 |    4 |
| 5 Open mid-rise         |   80 |  179 | 1267 |   31 |  105 |   21 |    0 |  36 |    0 |    0 |
| 6 Open low-rise         |  309 |    3 |  128 | 1571 |   13 |   19 |    6 |   9 |    0 |    0 |
| 8 Large low-rise        |   90 |   19 |  178 |   16 | 3804 |   49 |    9 | 142 |    0 |    0 |
| B Scattered trees       |    0 |    0 |    5 |    8 |   45 | 1475 |  192 |   0 |   11 |    2 |
| D Low plants            |    0 |    0 |    3 |    0 |    0 |  326 | 1228 |   0 |  175 |    1 |
| E Bare rock or paved    |    5 |    3 |    8 |    1 |   35 |    1 |    1 | 739 |   10 |    0 |
| F Bare soil or sand     |    0 |    0 |    0 |    0 |    0 |    0 |  143 |   3 | 1842 |    3 |
| G Water                 |    0 |    0 |    0 |    0 |    0 |    0 |    9 |   0 |    0 | 7341 |

## Config 4: AlphaEarth + UCPs

| reference \ predicted   |    3 |    4 |    5 |    6 |    8 |    B |   D |   E |    F |    G |
|:------------------------|-----:|-----:|-----:|-----:|-----:|-----:|----:|----:|-----:|-----:|
| 3 Compact low-rise      | 5638 |    6 |   77 |  254 |   12 |    0 |   0 |   2 |    0 |    0 |
| 4 Open high-rise        |   18 | 1053 |  191 |   15 |   47 |    3 |   0 |  30 |    0 |    1 |
| 5 Open mid-rise         |  160 |  228 | 1130 |   45 |  113 |    6 |   0 |  37 |    0 |    0 |
| 6 Open low-rise         |  301 |    0 |   84 | 1637 |    1 |   35 |   0 |   0 |    0 |    0 |
| 8 Large low-rise        |  102 |  137 |  372 |   39 | 3358 |    7 |   2 | 289 |    1 |    0 |
| B Scattered trees       |    0 |    0 |    2 |    1 |   23 | 1406 | 222 |  12 |   66 |    6 |
| D Low plants            |    0 |    0 |    0 |    0 |    0 |  215 | 861 |   0 |  650 |    7 |
| E Bare rock or paved    |    0 |   14 |   12 |    4 |   25 |    0 |   2 | 746 |    0 |    0 |
| F Bare soil or sand     |    0 |    0 |    0 |    0 |    0 |   13 | 404 |   1 | 1573 |    0 |
| G Water                 |    0 |    0 |    0 |    0 |    0 |    0 |  49 |   0 |    0 | 7301 |

## Config 5: TESSERA + UCPs

| reference \ predicted   |    3 |    4 |    5 |    6 |    8 |    B |   D |   E |    F |    G |
|:------------------------|-----:|-----:|-----:|-----:|-----:|-----:|----:|----:|-----:|-----:|
| 3 Compact low-rise      | 5552 |    6 |   68 |  304 |   58 |    1 |   0 |   0 |    0 |    0 |
| 4 Open high-rise        |   18 | 1021 |  199 |    5 |   85 |    6 |   1 |  16 |    1 |    6 |
| 5 Open mid-rise         |  117 |  215 | 1196 |   30 |  115 |   13 |   2 |  31 |    0 |    0 |
| 6 Open low-rise         |  329 |    2 |  116 | 1562 |   24 |   15 |  10 |   0 |    0 |    0 |
| 8 Large low-rise        |  168 |   34 |  271 |   51 | 3569 |   17 |  29 | 167 |    0 |    1 |
| B Scattered trees       |    0 |    0 |    4 |    7 |   24 | 1431 | 203 |   1 |   65 |    3 |
| D Low plants            |    0 |    0 |    0 |    7 |    0 |  279 | 871 |   0 |  573 |    3 |
| E Bare rock or paved    |    0 |   12 |    6 |    3 |   38 |    0 |   1 | 731 |    8 |    4 |
| F Bare soil or sand     |    0 |    0 |    0 |    1 |    0 |   22 | 343 |   3 | 1622 |    0 |
| G Water                 |    0 |    0 |    0 |    0 |    0 |    0 |  51 |   0 |    1 | 7298 |

