# R3. Hanoi: distance from each polygon to the nearest polygon of the same class in another fold

Edge-to-edge distance (m, rounded to 1 m by a5); polygons with valid pixels only. median_m / min_m over the polygons of the class; pct_lt_500m = share of the polygons closer than 500 m. Distance of every polygon: results/analysis/fold_distance/<city>_polygons.csv.

Source: analysis/a5_fold_distance.py → results/analysis/fold_distance/fold_distance.md. Manuscript: 4.1.

Exact values: [R3_fold_distance_hanoi.csv](R3_fold_distance_hanoi.csv).

| lcz   | lcz_label            |   polygons |   median_m |   min_m |   polygons_lt_100m |   polygons_lt_500m |   pct_lt_500m |
|:------|:---------------------|-----------:|-----------:|--------:|-------------------:|-------------------:|--------------:|
| 3     | 3 Compact low-rise   |         60 |       1741 |     518 |                  0 |                  0 |           0   |
| 4     | 4 Open high-rise     |         13 |       3505 |    2357 |                  0 |                  0 |           0   |
| 5     | 5 Open mid-rise      |         19 |       1947 |     451 |                  0 |                  2 |          10.5 |
| 6     | 6 Open low-rise      |         15 |       2391 |     494 |                  0 |                  2 |          13.3 |
| 8     | 8 Large low-rise     |         22 |       3457 |     801 |                  0 |                  0 |           0   |
| B     | B Scattered trees    |         23 |       2139 |     297 |                  0 |                  2 |           8.7 |
| D     | D Low plants         |         15 |       4418 |    1500 |                  0 |                  0 |           0   |
| E     | E Bare rock or paved |         64 |       1165 |     177 |                  0 |                 12 |          18.8 |
| F     | F Bare soil or sand  |         17 |       2113 |      75 |                  2 |                  2 |          11.8 |
| G     | G Water              |         20 |       1896 |     808 |                  0 |                  0 |           0   |
| All   | All                  |        268 |       1893 |      75 |                  2 |                 20 |           7.5 |
