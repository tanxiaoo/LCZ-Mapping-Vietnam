# A2. Ho Chi Minh City: paired difference in macro-F1 between configurations, pixel-based

Row minus column, with the paired 95 % CI (the same bootstrap replicates for every config). significant = CI excludes 0; *italics* in this view = CI includes 0. Configs: 0 = UCPs only; 1 = S2 single date; 2 = S2 composite; 3 = PRISMA; 4 = AlphaEarth; 5 = TESSERA.

Source: scripts/11_compare_configs.py → results/<city>/extra/config_diff.csv. Manuscript: 4.5; Sect. 5 (in revision).

Exact values: [A2_diff_macrof1_hcmc_pixel.csv](A2_diff_macrof1_hcmc_pixel.csv).

| row − column     | 0                    | 1                       | 2                       | 3                        | 4                        | 5                       |
|:-----------------|:---------------------|:------------------------|:------------------------|:-------------------------|:-------------------------|:------------------------|
| 0 UCPs only      | —                    | -0.109 [-0.137, -0.079] | -0.135 [-0.164, -0.104] | -0.163 [-0.200, -0.125]  | -0.192 [-0.231, -0.151]  | -0.155 [-0.191, -0.121] |
| 1 S2 single date | 0.109 [0.079, 0.137] | —                       | -0.026 [-0.048, -0.004] | -0.054 [-0.077, -0.030]  | -0.084 [-0.112, -0.057]  | -0.047 [-0.072, -0.021] |
| 2 S2 composite   | 0.135 [0.104, 0.164] | 0.026 [0.004, 0.048]    | —                       | -0.028 [-0.055, -0.001]  | -0.057 [-0.091, -0.026]  | -0.020 [-0.043, 0.000]  |
| 3 PRISMA         | 0.163 [0.125, 0.200] | 0.054 [0.030, 0.077]    | 0.028 [0.001, 0.055]    | —                        | *-0.030 [-0.062, 0.001]* | *0.007 [-0.027, 0.036]* |
| 4 AlphaEarth     | 0.192 [0.151, 0.231] | 0.084 [0.057, 0.112]    | 0.057 [0.026, 0.091]    | *0.030 [-0.001, 0.062]*  | —                        | 0.037 [0.008, 0.064]    |
| 5 TESSERA        | 0.155 [0.121, 0.191] | 0.047 [0.021, 0.072]    | 0.020 [0.000, 0.043]    | *-0.007 [-0.036, 0.027]* | -0.037 [-0.064, -0.008]  | —                       |
