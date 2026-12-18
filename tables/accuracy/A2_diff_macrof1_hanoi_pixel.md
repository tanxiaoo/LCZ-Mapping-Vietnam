# A2. Hanoi: paired difference in macro-F1 between configurations, pixel-based

Row minus column, with the paired 95 % CI (the same bootstrap replicates for every config). significant = CI excludes 0; *italics* in this view = CI includes 0. Configs: 0 = UCPs only; 1 = S2 single date; 2 = S2 composite; 3 = PRISMA; 4 = AlphaEarth; 5 = TESSERA.

Source: scripts/11_compare_configs.py → results/<city>/extra/config_diff.csv. Manuscript: 4.5; Sect. 5 (in revision).

Exact values: [A2_diff_macrof1_hanoi_pixel.csv](A2_diff_macrof1_hanoi_pixel.csv).

| row − column     | 0                    | 1                        | 2                       | 3                       | 4                        | 5                        |
|:-----------------|:---------------------|:-------------------------|:------------------------|:------------------------|:-------------------------|:-------------------------|
| 0 UCPs only      | —                    | -0.179 [-0.211, -0.145]  | -0.128 [-0.160, -0.095] | -0.210 [-0.251, -0.169] | -0.148 [-0.189, -0.105]  | -0.159 [-0.197, -0.115]  |
| 1 S2 single date | 0.179 [0.145, 0.211] | —                        | 0.050 [0.012, 0.084]    | -0.031 [-0.046, -0.016] | *0.031 [-0.013, 0.071]*  | *0.020 [-0.018, 0.058]*  |
| 2 S2 composite   | 0.128 [0.095, 0.160] | -0.050 [-0.084, -0.012]  | —                       | -0.081 [-0.118, -0.042] | *-0.019 [-0.052, 0.009]* | -0.031 [-0.057, -0.002]  |
| 3 PRISMA         | 0.210 [0.169, 0.251] | 0.031 [0.016, 0.046]     | 0.081 [0.042, 0.118]    | —                       | 0.062 [0.016, 0.104]     | 0.051 [0.018, 0.088]     |
| 4 AlphaEarth     | 0.148 [0.105, 0.189] | *-0.031 [-0.071, 0.013]* | *0.019 [-0.009, 0.052]* | -0.062 [-0.104, -0.016] | —                        | *-0.011 [-0.038, 0.016]* |
| 5 TESSERA        | 0.159 [0.115, 0.197] | *-0.020 [-0.058, 0.018]* | 0.031 [0.002, 0.057]    | -0.051 [-0.088, -0.018] | *0.011 [-0.016, 0.038]*  | —                        |
