# R4a. HCMC: NDVI of the reference polygons, Sentinel-2 single date (2025-01-31) vs PRISMA date (2025-03-19), per class

NDVI = (NIR - red) / (NIR + red); S2 B8A and B4; PRISMA bands [655.4, 664.9, 674.5] (red) and [860.0, 870.7] nm (NIR). Polygon mean; a date is used for a polygon only if >= 90% of it is valid (Cloud Score+). Adjusted difference = difference minus the median difference of all other reference polygons (sensor and processing offset). Changed clearly = |adjusted PRISMA - S2 01-31| > 0.2. Offset (median over all polygons): PRISMA - S2 01-31 +0.086; S2 02-28 - S2 01-31 +0.005; PRISMA - S2 02-28 +0.070. Median |adjusted PRISMA - S2 01-31| over the 206 checked polygons: 0.022. Cross-check S2 01-31, Earth Engine 10 m vs 30 m grid layer: median |difference| 0.004.

Source: analysis/a8_hcmc_label_date_ndvi.py → results/analysis/hcmc_label_date_ndvi/ndvi.md. Manuscript: 3.3, Fig. f_polygons.

Exact values: [R4a_hcmc_ndvi_per_class.csv](R4a_hcmc_ndvi_per_class.csv).

| lcz_label            |   polygons |   checked |   n_abs_adj_gt_0.10 |   n_changed_abs_adj_gt_0.20 |   n_changed_down |   ndvi_s2_20250131_median |   ndvi_prisma_20250319_median |   adj_diff_median |   adj_diff_min |   adj_diff_max |
|:---------------------|-----------:|----------:|--------------------:|----------------------------:|-----------------:|--------------------------:|------------------------------:|------------------:|---------------:|---------------:|
| 1 Compact high-rise  |         13 |        13 |                   0 |                           0 |                0 |                     0.211 |                         0.311 |             0.023 |         -0.039 |          0.052 |
| 2 Compact mid-rise   |         17 |        17 |                   0 |                           0 |                0 |                     0.157 |                         0.235 |            -0.013 |         -0.029 |          0.044 |
| 3 Compact low-rise   |         36 |        36 |                   0 |                           0 |                0 |                     0.126 |                         0.222 |             0.006 |         -0.014 |          0.058 |
| 4 Open high-rise     |         11 |        11 |                   0 |                           0 |                0 |                     0.31  |                         0.434 |             0.006 |         -0.026 |          0.044 |
| 5 Open mid-rise      |         13 |        13 |                   0 |                           0 |                0 |                     0.273 |                         0.378 |             0.019 |         -0.023 |          0.067 |
| 6 Open low-rise      |         24 |        24 |                   0 |                           0 |                0 |                     0.45  |                         0.558 |             0.003 |         -0.076 |          0.067 |
| 8 Large low-rise     |         11 |        11 |                   1 |                           0 |                0 |                     0.152 |                         0.274 |             0.013 |         -0.016 |          0.107 |
| 9 Sparsely built     |         11 |        11 |                   1 |                           0 |                0 |                     0.533 |                         0.597 |            -0.021 |         -0.117 |          0.083 |
| A Dense trees        |         14 |        14 |                   1 |                           0 |                0 |                     0.797 |                         0.888 |             0.005 |         -0.092 |          0.124 |
| B Scattered trees    |         11 |        11 |                   2 |                           0 |                0 |                     0.784 |                         0.855 |            -0.024 |         -0.174 |          0.01  |
| D Low plants         |         13 |        13 |                   3 |                           2 |                2 |                     0.757 |                         0.784 |            -0.045 |         -0.253 |          0.056 |
| E Bare rock or paved |         10 |        10 |                   1 |                           0 |                0 |                     0.083 |                         0.226 |             0.027 |         -0.006 |          0.107 |
| F Bare soil or sand  |         12 |        11 |                   6 |                           6 |                6 |                     0.8   |                         0.405 |            -0.411 |         -0.601 |          0.024 |
| G Water              |         11 |        11 |                   7 |                           5 |                0 |                    -0.271 |                        -0.211 |             0.071 |         -0.162 |          0.546 |
