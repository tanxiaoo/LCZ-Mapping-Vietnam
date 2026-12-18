# R4b. HCMC: reference polygons whose NDVI changed clearly between the Sentinel-2 single date and the PRISMA date

Changed clearly = |adjusted PRISMA − S2 2025-01-31 difference| > 0.20 (adjusted = minus the median difference of all polygons). s2_0228_gee_ndvi = S2 2025-02-28 (empty where < 90 % valid). The six bare soil (F) polygons are those of Fig. f_polygons.

Source: analysis/a8_hcmc_label_date_ndvi.py → results/analysis/hcmc_label_date_ndvi/polygons.csv. Manuscript: 3.3, Fig. f_polygons.

Exact values: [R4b_hcmc_ndvi_changed_polygons.csv](R4b_hcmc_ndvi_changed_polygons.csv).

|   pid | lcz_label           | source   |   s2_0131_ndvi |   s2_0228_gee_ndvi |   prisma_0319_ndvi |   d_prisma_s2_adj |
|------:|:--------------------|:---------|---------------:|-------------------:|-------------------:|------------------:|
|   120 | D Low plants        | original |          0.826 |              0.802 |              0.660 |            -0.253 |
|   119 | D Low plants        | original |          0.811 |              0.802 |              0.669 |            -0.229 |
|    37 | F Bare soil or sand | original |          0.882 |              0.548 |              0.367 |            -0.601 |
|   122 | F Bare soil or sand | original |          0.880 |              0.832 |              0.405 |            -0.562 |
|   145 | F Bare soil or sand | original |          0.852 |              0.684 |              0.413 |            -0.526 |
|    87 | F Bare soil or sand | original |          0.830 |              0.693 |              0.420 |            -0.497 |
|   142 | F Bare soil or sand | original |          0.805 |              0.589 |              0.417 |            -0.474 |
|   143 | F Bare soil or sand | original |          0.800 |              0.736 |              0.475 |            -0.411 |
|   206 | G Water             | added    |         -0.110 |             -0.024 |              0.204 |             0.228 |
|    74 | G Water             | original |          0.202 |            nan     |              0.558 |             0.271 |
|   106 | G Water             | original |         -0.124 |             -0.089 |              0.249 |             0.287 |
|   173 | G Water             | original |          0.249 |            nan     |              0.674 |             0.339 |
|    67 | G Water             | original |          0.140 |            nan     |              0.773 |             0.546 |
