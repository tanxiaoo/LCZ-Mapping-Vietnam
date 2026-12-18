# R2. Reference pixels, common valid mask, training sample and spatial blocks

Common valid mask = pixels with data in every predictor of every configuration, so all configurations use the same reference pixels.

Source: scripts/06_folds.py → results/<city>/extra/folds.md. Manuscript: 4.1.

Exact values: [R2_reference_pixels_summary.csv](R2_reference_pixels_summary.csv).

| quantity                                                |   hanoi |   hcmc |
|:--------------------------------------------------------|--------:|-------:|
| reference pixels (polygons rasterised on the 30 m grid) |   29899 |  43377 |
| removed by the common valid mask                        |     853 |    267 |
| kept (valid, used for testing)                          |   29046 |  43110 |
| training sample (≤ 50 per polygon)                      |   10673 |  10284 |
| non-empty 2 km blocks                                   |     145 |    136 |
| outer folds                                             |       5 |      5 |
