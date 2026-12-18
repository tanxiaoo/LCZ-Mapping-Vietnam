# A2. Ho Chi Minh City: paired difference in OA between configurations, polygon-balanced

Row minus column, with the paired 95 % CI (the same bootstrap replicates for every config). significant = CI excludes 0; *italics* in this view = CI includes 0. Configs: 0 = UCPs only; 1 = S2 single date; 2 = S2 composite; 3 = PRISMA; 4 = AlphaEarth; 5 = TESSERA.

Source: scripts/11_compare_configs.py → results/<city>/extra/config_diff.csv. Manuscript: 4.5; Sect. 5 (in revision).

Exact values: [A2_diff_oa_hcmc_polygon.csv](A2_diff_oa_hcmc_polygon.csv).

| row − column     | 0                    | 1                       | 2                       | 3                        | 4                       | 5                        |
|:-----------------|:---------------------|:------------------------|:------------------------|:-------------------------|:------------------------|:-------------------------|
| 0 UCPs only      | —                    | -0.113 [-0.142, -0.083] | -0.135 [-0.163, -0.106] | -0.150 [-0.185, -0.114]  | -0.184 [-0.221, -0.144] | -0.155 [-0.187, -0.122]  |
| 1 S2 single date | 0.113 [0.083, 0.142] | —                       | -0.023 [-0.043, -0.001] | -0.037 [-0.059, -0.014]  | -0.071 [-0.101, -0.040] | -0.043 [-0.064, -0.020]  |
| 2 S2 composite   | 0.135 [0.106, 0.163] | 0.023 [0.001, 0.043]    | —                       | *-0.014 [-0.043, 0.013]* | -0.048 [-0.083, -0.015] | *-0.020 [-0.044, 0.002]* |
| 3 PRISMA         | 0.150 [0.114, 0.185] | 0.037 [0.014, 0.059]    | *0.014 [-0.013, 0.043]* | —                        | -0.034 [-0.065, -0.003] | *-0.006 [-0.033, 0.026]* |
| 4 AlphaEarth     | 0.184 [0.144, 0.221] | 0.071 [0.040, 0.101]    | 0.048 [0.015, 0.083]    | 0.034 [0.003, 0.065]     | —                       | 0.028 [0.000, 0.054]     |
| 5 TESSERA        | 0.155 [0.122, 0.187] | 0.043 [0.020, 0.064]    | *0.020 [-0.002, 0.044]* | *0.006 [-0.026, 0.033]*  | -0.028 [-0.054, 0.000]  | —                        |
