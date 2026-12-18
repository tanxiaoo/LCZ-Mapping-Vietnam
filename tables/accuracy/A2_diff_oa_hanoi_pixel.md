# A2. Hanoi: paired difference in OA between configurations, pixel-based

Row minus column, with the paired 95 % CI (the same bootstrap replicates for every config). significant = CI excludes 0; *italics* in this view = CI includes 0. Configs: 0 = UCPs only; 1 = S2 single date; 2 = S2 composite; 3 = PRISMA; 4 = AlphaEarth; 5 = TESSERA.

Source: scripts/11_compare_configs.py → results/<city>/extra/config_diff.csv. Manuscript: 4.5; Sect. 5 (in revision).

Exact values: [A2_diff_oa_hanoi_pixel.csv](A2_diff_oa_hanoi_pixel.csv).

| row − column     | 0                    | 1                        | 2                       | 3                       | 4                        | 5                        |
|:-----------------|:---------------------|:-------------------------|:------------------------|:------------------------|:-------------------------|:-------------------------|
| 0 UCPs only      | —                    | -0.155 [-0.192, -0.119]  | -0.126 [-0.157, -0.096] | -0.182 [-0.225, -0.143] | -0.139 [-0.174, -0.106]  | -0.144 [-0.182, -0.107]  |
| 1 S2 single date | 0.155 [0.119, 0.192] | —                        | 0.028 [0.003, 0.057]    | -0.028 [-0.040, -0.016] | *0.016 [-0.013, 0.046]*  | *0.011 [-0.014, 0.038]*  |
| 2 S2 composite   | 0.126 [0.096, 0.157] | -0.028 [-0.057, -0.003]  | —                       | -0.056 [-0.087, -0.030] | *-0.013 [-0.035, 0.007]* | *-0.018 [-0.039, 0.001]* |
| 3 PRISMA         | 0.182 [0.143, 0.225] | 0.028 [0.016, 0.040]     | 0.056 [0.030, 0.087]    | —                       | 0.044 [0.016, 0.075]     | 0.038 [0.017, 0.064]     |
| 4 AlphaEarth     | 0.139 [0.106, 0.174] | *-0.016 [-0.046, 0.013]* | *0.013 [-0.007, 0.035]* | -0.044 [-0.075, -0.016] | —                        | *-0.005 [-0.026, 0.014]* |
| 5 TESSERA        | 0.144 [0.107, 0.182] | *-0.011 [-0.038, 0.014]* | *0.018 [-0.001, 0.039]* | -0.038 [-0.064, -0.017] | *0.005 [-0.014, 0.026]*  | —                        |
