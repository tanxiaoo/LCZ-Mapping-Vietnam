# R1. Ho Chi Minh City: reference polygons and pixels per LCZ class, and polygons per spatial fold

polygons_original = polygons of the original set; polygons_added = polygons added for under-represented classes. valid_pixels = 30 m pixels inside the common valid mask (all used for testing); training_pixels = the sample of up to 50 pixels per polygon. fold_1..5 = polygons per outer fold (2 km blocks).

Source: analysis/a6_reference_per_class.py → results/analysis/reference_per_class/hcmc.csv. Manuscript: 3.3 (cited: 'full numbers per class'), 4.1.

Exact values: [R1_reference_per_class_hcmc.csv](R1_reference_per_class_hcmc.csv).

| lcz   | lcz_label            |   polygons |   polygons_original |   polygons_added |   valid_pixels |   training_pixels |   fold_1 |   fold_2 |   fold_3 |   fold_4 |   fold_5 |
|:------|:---------------------|-----------:|--------------------:|-----------------:|---------------:|------------------:|---------:|---------:|---------:|---------:|---------:|
| 1     | 1 Compact high-rise  |         13 |                  13 |                0 |           1293 |               625 |        2 |        2 |        2 |        5 |        2 |
| 2     | 2 Compact mid-rise   |         17 |                  17 |                0 |           2611 |               850 |        3 |        4 |        2 |        3 |        5 |
| 3     | 3 Compact low-rise   |         36 |                  36 |                0 |           4636 |              1800 |       10 |        8 |        6 |        6 |        6 |
| 4     | 4 Open high-rise     |         11 |                   9 |                2 |           1681 |               537 |        2 |        2 |        2 |        3 |        2 |
| 5     | 5 Open mid-rise      |         13 |                  13 |                0 |           2189 |               650 |        3 |        2 |        2 |        3 |        3 |
| 6     | 6 Open low-rise      |         24 |                  24 |                0 |           4682 |              1189 |        5 |        5 |        4 |        5 |        5 |
| 8     | 8 Large low-rise     |         11 |                  11 |                0 |           3233 |               550 |        2 |        2 |        2 |        3 |        2 |
| 9     | 9 Sparsely built     |         11 |                   9 |                2 |           3296 |               550 |        3 |        2 |        2 |        2 |        2 |
| A     | A Dense trees        |         14 |                  14 |                0 |           3172 |               700 |        3 |        3 |        2 |        3 |        3 |
| B     | B Scattered trees    |         11 |                   9 |                2 |           2496 |               536 |        3 |        2 |        2 |        2 |        2 |
| D     | D Low plants         |         13 |                  13 |                0 |           2555 |               650 |        2 |        2 |        3 |        2 |        4 |
| E     | E Bare rock or paved |         10 |                   5 |                5 |           1544 |               500 |        1 |        2 |        3 |        2 |        2 |
| F     | F Bare soil or sand  |         12 |                  12 |                0 |           3229 |               600 |        2 |        2 |        3 |        3 |        2 |
| G     | G Water              |         11 |                  10 |                1 |           6493 |               547 |        2 |        1 |        2 |        3 |        3 |
| All   | All                  |        207 |                 195 |               12 |          43110 |             10284 |       43 |       39 |       37 |       45 |       43 |
