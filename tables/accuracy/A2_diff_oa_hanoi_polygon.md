# A2. Hanoi: paired difference in OA between configurations, polygon-balanced

Row minus column, with the paired 95 % CI (the same bootstrap replicates for every config). significant = CI excludes 0; *italics* in this view = CI includes 0. Configs: 0 = UCPs only; 1 = S2 single date; 2 = S2 composite; 3 = PRISMA; 4 = AlphaEarth; 5 = TESSERA.

Source: scripts/11_compare_configs.py → results/<city>/extra/config_diff.csv. Manuscript: 4.5; Sect. 5 (in revision).

Exact values: [A2_diff_oa_hanoi_polygon.csv](A2_diff_oa_hanoi_polygon.csv).

| row − column     | 0                    | 1                        | 2                       | 3                       | 4                        | 5                       |
|:-----------------|:---------------------|:-------------------------|:------------------------|:------------------------|:-------------------------|:------------------------|
| 0 UCPs only      | —                    | -0.142 [-0.175, -0.111]  | -0.111 [-0.142, -0.080] | -0.169 [-0.210, -0.131] | -0.132 [-0.169, -0.096]  | -0.131 [-0.166, -0.098] |
| 1 S2 single date | 0.142 [0.111, 0.175] | —                        | 0.031 [0.010, 0.054]    | -0.027 [-0.039, -0.015] | *0.010 [-0.019, 0.040]*  | *0.011 [-0.012, 0.035]* |
| 2 S2 composite   | 0.111 [0.080, 0.142] | -0.031 [-0.054, -0.010]  | —                       | -0.058 [-0.085, -0.034] | *-0.021 [-0.047, 0.005]* | -0.020 [-0.041, 0.000]  |
| 3 PRISMA         | 0.169 [0.131, 0.210] | 0.027 [0.015, 0.039]     | 0.058 [0.034, 0.085]    | —                       | 0.037 [0.008, 0.070]     | 0.038 [0.014, 0.064]    |
| 4 AlphaEarth     | 0.132 [0.096, 0.169] | *-0.010 [-0.040, 0.019]* | *0.021 [-0.005, 0.047]* | -0.037 [-0.070, -0.008] | —                        | *0.001 [-0.014, 0.017]* |
| 5 TESSERA        | 0.131 [0.098, 0.166] | *-0.011 [-0.035, 0.012]* | 0.020 [0.000, 0.041]    | -0.038 [-0.064, -0.014] | *-0.001 [-0.017, 0.014]* | —                       |
