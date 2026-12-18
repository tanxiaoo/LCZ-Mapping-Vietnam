# A2. Ho Chi Minh City: paired difference in OA between configurations, pixel-based

Row minus column, with the paired 95 % CI (the same bootstrap replicates for every config). significant = CI excludes 0; *italics* in this view = CI includes 0. Configs: 0 = UCPs only; 1 = S2 single date; 2 = S2 composite; 3 = PRISMA; 4 = AlphaEarth; 5 = TESSERA.

Source: scripts/11_compare_configs.py → results/<city>/extra/config_diff.csv. Manuscript: 4.5; Sect. 5 (in revision).

Exact values: [A2_diff_oa_hcmc_pixel.csv](A2_diff_oa_hcmc_pixel.csv).

| row − column     | 0                    | 1                       | 2                       | 3                        | 4                        | 5                        |
|:-----------------|:---------------------|:------------------------|:------------------------|:-------------------------|:-------------------------|:-------------------------|
| 0 UCPs only      | —                    | -0.104 [-0.137, -0.071] | -0.127 [-0.163, -0.094] | -0.153 [-0.199, -0.110]  | -0.177 [-0.220, -0.134]  | -0.142 [-0.184, -0.105]  |
| 1 S2 single date | 0.104 [0.071, 0.137] | —                       | -0.023 [-0.043, -0.001] | -0.049 [-0.075, -0.023]  | -0.073 [-0.099, -0.046]  | -0.038 [-0.061, -0.013]  |
| 2 S2 composite   | 0.127 [0.094, 0.163] | 0.023 [0.001, 0.043]    | —                       | *-0.026 [-0.059, 0.004]* | -0.050 [-0.080, -0.021]  | *-0.015 [-0.034, 0.005]* |
| 3 PRISMA         | 0.153 [0.110, 0.199] | 0.049 [0.023, 0.075]    | *0.026 [-0.004, 0.059]* | —                        | *-0.024 [-0.056, 0.005]* | *0.011 [-0.019, 0.043]*  |
| 4 AlphaEarth     | 0.177 [0.134, 0.220] | 0.073 [0.046, 0.099]    | 0.050 [0.021, 0.080]    | *0.024 [-0.005, 0.056]*  | —                        | 0.035 [0.009, 0.061]     |
| 5 TESSERA        | 0.142 [0.105, 0.184] | 0.038 [0.013, 0.061]    | *0.015 [-0.005, 0.034]* | *-0.011 [-0.043, 0.019]* | -0.035 [-0.061, -0.009]  | —                        |
