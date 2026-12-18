# A2. Ho Chi Minh City: paired difference in macro-F1 between configurations, polygon-balanced

Row minus column, with the paired 95 % CI (the same bootstrap replicates for every config). significant = CI excludes 0; *italics* in this view = CI includes 0. Configs: 0 = UCPs only; 1 = S2 single date; 2 = S2 composite; 3 = PRISMA; 4 = AlphaEarth; 5 = TESSERA.

Source: scripts/11_compare_configs.py → results/<city>/extra/config_diff.csv. Manuscript: 4.5; Sect. 5 (in revision).

Exact values: [A2_diff_macrof1_hcmc_polygon.csv](A2_diff_macrof1_hcmc_polygon.csv).

| row − column     | 0                    | 1                       | 2                        | 3                        | 4                        | 5                        |
|:-----------------|:---------------------|:------------------------|:-------------------------|:-------------------------|:-------------------------|:-------------------------|
| 0 UCPs only      | —                    | -0.119 [-0.149, -0.089] | -0.142 [-0.174, -0.112]  | -0.161 [-0.197, -0.127]  | -0.197 [-0.233, -0.155]  | -0.166 [-0.200, -0.131]  |
| 1 S2 single date | 0.119 [0.089, 0.149] | —                       | *-0.023 [-0.046, 0.002]* | -0.042 [-0.065, -0.019]  | -0.078 [-0.109, -0.045]  | -0.047 [-0.073, -0.018]  |
| 2 S2 composite   | 0.142 [0.112, 0.174] | *0.023 [-0.002, 0.046]* | —                        | *-0.019 [-0.047, 0.006]* | -0.055 [-0.093, -0.020]  | *-0.023 [-0.050, 0.001]* |
| 3 PRISMA         | 0.161 [0.127, 0.197] | 0.042 [0.019, 0.065]    | *0.019 [-0.006, 0.047]*  | —                        | -0.035 [-0.068, -0.002]  | *-0.004 [-0.035, 0.025]* |
| 4 AlphaEarth     | 0.197 [0.155, 0.233] | 0.078 [0.045, 0.109]    | 0.055 [0.020, 0.093]     | 0.035 [0.002, 0.068]     | —                        | *0.031 [-0.001, 0.059]*  |
| 5 TESSERA        | 0.166 [0.131, 0.200] | 0.047 [0.018, 0.073]    | *0.023 [-0.001, 0.050]*  | *0.004 [-0.025, 0.035]*  | *-0.031 [-0.059, 0.001]* | —                        |
