# R1. Hanoi: reference polygons and pixels per LCZ class, and polygons per spatial fold

polygons_original = polygons of the original set; polygons_added = polygons added for under-represented classes. valid_pixels = 30 m pixels inside the common valid mask (all used for testing); training_pixels = the sample of up to 50 pixels per polygon. fold_1..5 = polygons per outer fold (2 km blocks).

Source: analysis/a6_reference_per_class.py → results/analysis/reference_per_class/hanoi.csv. Manuscript: 3.3 (cited: 'full numbers per class'), 4.1.

Exact values: [R1_reference_per_class_hanoi.csv](R1_reference_per_class_hanoi.csv).

| lcz   | lcz_label            |   polygons |   polygons_original |   polygons_added |   valid_pixels |   training_pixels |   fold_1 |   fold_2 |   fold_3 |   fold_4 |   fold_5 |
|:------|:---------------------|-----------:|--------------------:|-----------------:|---------------:|------------------:|---------:|---------:|---------:|---------:|---------:|
| 3     | 3 Compact low-rise   |         60 |                  60 |                0 |           5989 |              2922 |       11 |       14 |       13 |       12 |       10 |
| 4     | 4 Open high-rise     |         13 |                   5 |                8 |           1358 |               580 |        2 |        3 |        3 |        3 |        2 |
| 5     | 5 Open mid-rise      |         19 |                  19 |                0 |           1719 |               944 |        4 |        3 |        3 |        4 |        5 |
| 6     | 6 Open low-rise      |         15 |                  15 |                0 |           2058 |               750 |        4 |        3 |        2 |        3 |        3 |
| 8     | 8 Large low-rise     |         22 |                  22 |                0 |           4307 |              1098 |        5 |        4 |        5 |        4 |        4 |
| B     | B Scattered trees    |         23 |                  23 |                0 |           1738 |              1050 |        4 |        6 |        4 |        5 |        4 |
| D     | D Low plants         |         15 |                  15 |                0 |           1733 |               741 |        3 |        3 |        2 |        3 |        4 |
| E     | E Bare rock or paved |         64 |                  64 |                0 |            803 |               803 |       10 |       14 |       13 |       15 |       12 |
| F     | F Bare soil or sand  |         17 |                  17 |                0 |           1991 |               800 |        3 |        3 |        3 |        5 |        3 |
| G     | G Water              |         20 |                  20 |                0 |           7350 |               985 |        5 |        4 |        4 |        3 |        4 |
| All   | All                  |        268 |                 260 |                8 |          29046 |             10673 |       51 |       57 |       52 |       57 |       51 |
