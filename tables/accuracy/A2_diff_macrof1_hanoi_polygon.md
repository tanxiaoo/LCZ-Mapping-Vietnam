# A2. Hanoi: paired difference in macro-F1 between configurations, polygon-balanced

Row minus column, with the paired 95 % CI (the same bootstrap replicates for every config). significant = CI excludes 0; *italics* in this view = CI includes 0. Configs: 0 = UCPs only; 1 = S2 single date; 2 = S2 composite; 3 = PRISMA; 4 = AlphaEarth; 5 = TESSERA.

Source: scripts/11_compare_configs.py → results/<city>/extra/config_diff.csv. Manuscript: 4.5; Sect. 5 (in revision).

Exact values: [A2_diff_macrof1_hanoi_polygon.csv](A2_diff_macrof1_hanoi_polygon.csv).

| row − column     | 0                    | 1                        | 2                       | 3                       | 4                        | 5                        |
|:-----------------|:---------------------|:-------------------------|:------------------------|:------------------------|:-------------------------|:-------------------------|
| 0 UCPs only      | —                    | -0.174 [-0.208, -0.143]  | -0.124 [-0.156, -0.090] | -0.204 [-0.245, -0.164] | -0.147 [-0.191, -0.105]  | -0.147 [-0.187, -0.107]  |
| 1 S2 single date | 0.174 [0.143, 0.208] | —                        | 0.049 [0.020, 0.079]    | -0.030 [-0.046, -0.016] | *0.027 [-0.015, 0.066]*  | *0.027 [-0.007, 0.058]*  |
| 2 S2 composite   | 0.124 [0.090, 0.156] | -0.049 [-0.079, -0.020]  | —                       | -0.080 [-0.114, -0.048] | *-0.023 [-0.056, 0.010]* | *-0.023 [-0.052, 0.006]* |
| 3 PRISMA         | 0.204 [0.164, 0.245] | 0.030 [0.016, 0.046]     | 0.080 [0.048, 0.114]    | —                       | 0.057 [0.017, 0.099]     | 0.057 [0.025, 0.092]     |
| 4 AlphaEarth     | 0.147 [0.105, 0.191] | *-0.027 [-0.066, 0.015]* | *0.023 [-0.010, 0.056]* | -0.057 [-0.099, -0.017] | —                        | *0.000 [-0.020, 0.024]*  |
| 5 TESSERA        | 0.147 [0.107, 0.187] | *-0.027 [-0.058, 0.007]* | *0.023 [-0.006, 0.052]* | -0.057 [-0.092, -0.025] | *0.000 [-0.024, 0.020]*  | —                        |
