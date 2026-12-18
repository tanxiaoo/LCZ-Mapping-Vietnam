# R3. Ho Chi Minh City: distance from each polygon to the nearest polygon of the same class in another fold

Edge-to-edge distance (m, rounded to 1 m by a5); polygons with valid pixels only. median_m / min_m over the polygons of the class; pct_lt_500m = share of the polygons closer than 500 m. Distance of every polygon: results/analysis/fold_distance/<city>_polygons.csv.

Source: analysis/a5_fold_distance.py → results/analysis/fold_distance/fold_distance.md. Manuscript: 4.1.

Exact values: [R3_fold_distance_hcmc.csv](R3_fold_distance_hcmc.csv).

| lcz   | lcz_label            |   polygons |   median_m |   min_m |   polygons_lt_100m |   polygons_lt_500m |   pct_lt_500m |
|:------|:---------------------|-----------:|-----------:|--------:|-------------------:|-------------------:|--------------:|
| 1     | 1 Compact high-rise  |         13 |       1256 |     429 |                  0 |                  2 |          15.4 |
| 2     | 2 Compact mid-rise   |         17 |        781 |     224 |                  0 |                  2 |          11.8 |
| 3     | 3 Compact low-rise   |         36 |       1811 |     466 |                  0 |                  4 |          11.1 |
| 4     | 4 Open high-rise     |         11 |       3373 |    2284 |                  0 |                  0 |           0   |
| 5     | 5 Open mid-rise      |         13 |       1264 |     304 |                  0 |                  4 |          30.8 |
| 6     | 6 Open low-rise      |         24 |       2973 |    1567 |                  0 |                  0 |           0   |
| 8     | 8 Large low-rise     |         11 |       2724 |    1091 |                  0 |                  0 |           0   |
| 9     | 9 Sparsely built     |         11 |       2976 |     922 |                  0 |                  0 |           0   |
| A     | A Dense trees        |         14 |       1062 |     233 |                  0 |                  3 |          21.4 |
| B     | B Scattered trees    |         11 |       2688 |    1002 |                  0 |                  0 |           0   |
| D     | D Low plants         |         13 |       1737 |     383 |                  0 |                  2 |          15.4 |
| E     | E Bare rock or paved |         10 |       5881 |     405 |                  0 |                  2 |          20   |
| F     | F Bare soil or sand  |         12 |       2020 |     978 |                  0 |                  0 |           0   |
| G     | G Water              |         11 |       1538 |     703 |                  0 |                  0 |           0   |
| All   | All                  |        207 |       2141 |     224 |                  0 |                 19 |           9.2 |
