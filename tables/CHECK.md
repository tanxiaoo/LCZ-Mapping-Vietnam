# Check of the tables against Results_Summary and the manuscript

Written by `python scripts/12_tables.py --check`.
Summary: 0 report table(s) with a mismatch; 0 of 204 statements of the report text mismatch; 1 manuscript mismatch(es); 1 manuscript item(s) not verifiable or to check.


## 1. Results_Summary tables vs tables/

Each LaTeX table of `report/Results_Summary/tables/` (rerun `make_tables.py` and `make_s2_cloud_tables.py` first) is read number by number and compared with the exact value in tables/ (rounded the same way).

| Report table | numbers | result |
|---|---:|---|
| hanoi_accuracy.tex | 72 | OK |
| hanoi_class_pixel.tex | 180 | OK |
| hanoi_precision_pixel.tex | 180 | OK |
| hanoi_recall_pixel.tex | 180 | OK |
| hanoi_diff_OA_pixel.tex | 90 | OK |
| hanoi_diff_F1_pixel.tex | 90 | OK |
| hanoi_class_polygon.tex | 180 | OK |
| hanoi_precision_polygon.tex | 180 | OK |
| hanoi_recall_polygon.tex | 180 | OK |
| hanoi_diff_OA_polygon.tex | 90 | OK |
| hanoi_diff_F1_polygon.tex | 90 | OK |
| hanoi_drop.tex | 72 | OK |
| hanoi_reference.tex | 90 | OK |
| hanoi_coverage.tex | 14 | OK |
| hanoi_fold_distance.tex | 55 | OK |
| hanoi_s2_cloud.tex | 155 | OK |
| hcmc_accuracy.tex | 72 | OK |
| hcmc_class_pixel.tex | 252 | OK |
| hcmc_precision_pixel.tex | 252 | OK |
| hcmc_recall_pixel.tex | 252 | OK |
| hcmc_diff_OA_pixel.tex | 90 | OK |
| hcmc_diff_F1_pixel.tex | 90 | OK |
| hcmc_class_polygon.tex | 252 | OK |
| hcmc_precision_polygon.tex | 252 | OK |
| hcmc_recall_polygon.tex | 252 | OK |
| hcmc_diff_OA_polygon.tex | 90 | OK |
| hcmc_diff_F1_polygon.tex | 90 | OK |
| hcmc_drop.tex | 72 | OK |
| hcmc_reference.tex | 126 | OK |
| hcmc_coverage.tex | 14 | OK |
| hcmc_fold_distance.tex | 75 | OK |
| hcmc_s2_cloud.tex | 250 | OK |
| s2_composite_stats.tex | 26 | OK |
| s2_per_month.tex | 104 | OK |
| s1_per_month.tex | 30 | OK |
| prisma_pcs.tex | 19 | OK |

## 2. Results_Summary text

Each quantitative statement of the text of `Results_Summary.tex` (data checks, results for Hanoi and HCMC, comparison), recomputed from the tables and rounded as the report writes it.

| Part | Statement | Report | Tables | Result |
|---|---|---|---|---|
| Data | Hanoi same-day S2 cloud (%) | 0.001 | 0.001 | OK |
| Data | Hanoi S2 acquisitions within ±60 days | 31 | 31 | OK |
| Data | Hanoi other usable dates | 2025-11-23, 2025-12-18, 2026-01-07 | 2025-11-23, 2025-12-18, 2026-01-07 | OK |
| Data | HCMC S2 acquisitions within ±60 days | 50 | 50 | OK |
| Data | HCMC: no usable acquisition within 40 days | none | [] | OK |
| Data | HCMC orbit 118: AOI covered (%) | 74–81 | 74–81 | OK |
| Data | HCMC 2025-02-28: cloud (%) | 0.15 | 0.15 | OK |
| Data | HCMC 2025-02-28: AOI missed (%) | 23 | 23 | OK |
| Data | HCMC 2025-02-05 vs 01-31: times more cloud (approximate, ± 10 %) | ≈ 15 | 15.2 | OK |
| Data | HCMC 2025-02-05 vs 01-31: times more shadow (approximate, ± 10 %) | ≈ 70 | 72.6 | OK |
| Data | HCMC 2025-02-05: cloud (%) | 3.75 | 3.75 | OK |
| Data | HCMC 2025-02-05: shadow (%) | 3.40 | 3.40 | OK |
| Data | Hanoi: S2 acquisitions / with valid pixels / ≥ 50 % valid | 86 / 32 / 11 | 86 / 32 / 11 | OK |
| Data | Ho Chi Minh City: S2 acquisitions / with valid pixels / ≥ 50 % valid | 171 / 126 / 33 | 171 / 126 / 33 | OK |
| Data | Hanoi Feb–Apr + Jul–Oct clear-equivalent days | < 2 | 1.93 | OK |
| Data | HCMC: month with the fewest valid observations | Sep | Sep | OK |
| Data | Hanoi: median valid observations / months | 14 / 7 | 14 / 7 | OK |
| Data | Ho Chi Minh City: median valid observations / months | 39 / 11 | 39 / 11 | OK |
| Data | Hanoi: AOI pixels | 1007628 | 1007628 | OK |
| Data | Ho Chi Minh City: AOI pixels | 1022375 | 1022375 | OK |
| Data | Hanoi original polygons used | 260 of 261 | 260 of 261 | OK |
| Data | Hanoi: polygons < 100 m / < 500 m from a same-class polygon in another fold | 2 / 20 | 2 / 20 | OK |
| Data | Ho Chi Minh City: polygons < 100 m / < 500 m from a same-class polygon in another fold | 0 / 19 | 0 / 19 | OK |
| Data | Hanoi: < 100 m polygons are bare soil; < 500 m: 12 bare rock or paved | F 2; E 12 | F 2; E 12 | OK |
| Data | Hanoi: no polygon touches a same-class polygon in another fold | min > 0 | min 75 m | OK |
| Data | Ho Chi Minh City: no polygon touches a same-class polygon in another fold | min > 0 | min 224 m | OK |
| Hanoi | best OA (pixel) | Config 3 | Config 3 | OK |
| Hanoi | best macro-F1 (pixel) | Config 3 | Config 3 | OK |
| Hanoi | best OA (polygon) | Config 3 | Config 3 | OK |
| Hanoi | best macro-F1 (polygon) | Config 3 | Config 3 | OK |
| Hanoi | PRISMA macro-F1 pixel | 0.844 | 0.844 | OK |
| Hanoi | PRISMA macro-F1 polygon | 0.851 | 0.851 | OK |
| Hanoi | second macro-F1 (pixel) | Config 1 | Config 1 | OK |
| Hanoi | S2 single date macro-F1 pixel | 0.813 | 0.813 | OK |
| Hanoi | second macro-F1 (polygon) | Config 1 | Config 1 | OK |
| Hanoi | S2 single date macro-F1 polygon | 0.820 | 0.820 | OK |
| Hanoi | order after the single date (macro-F1 pixel) | 5, 4, 2 | 5, 4, 2 | OK |
| Hanoi | macro-F1 of TESSERA, AlphaEarth, composite | 0.763–0.794 | 0.763–0.794 | OK |
| Hanoi | UCPs macro-F1 pixel | 0.635 | 0.635 | OK |
| Hanoi | UCPs macro-F1 polygon | 0.647 | 0.647 | OK |
| Hanoi | every config significantly better than UCPs | yes | True | OK |
| Hanoi | gain over UCPs, OA | 0.11–0.18 | 0.11–0.18 | OK |
| Hanoi | gain over UCPs, macro-F1 | 0.12–0.21 | 0.12–0.21 | OK |
| Hanoi | PRISMA significantly better than all others, four matrices | yes | True | OK |
| Hanoi | PRISMA − S2 single, macro-F1 pixel | +0.031 | 0.031 | OK |
| Hanoi | PRISMA − composite, macro-F1 pixel | +0.081 | 0.081 | OK |
| Hanoi | single date > composite, four matrices | all four | macro-F1 pixel, macro-F1 polygon, OA pixel, OA polygon | OK |
| Hanoi | single − composite, macro-F1 pixel | +0.050 | 0.050 | OK |
| Hanoi | single − composite, macro-F1 polygon | +0.049 | 0.049 | OK |
| Hanoi | embeddings do not differ from each other or the single date | no significant pair | none | OK |
| Hanoi | AlphaEarth vs composite | not significant | none | OK |
| Hanoi | TESSERA > composite only in | macro-F1 pixel, OA polygon | macro-F1 pixel, OA polygon | OK |
| Hanoi | TESSERA − composite, macro-F1 pixel | +0.031 | 0.031 | OK |
| Hanoi | TESSERA − composite, OA polygon | +0.020 | 0.020 | OK |
| Hanoi | PRISMA best pixel F1 for | 3, 4, 5, 8, F | 3, 4, 5, 8, F | OK |
| Hanoi | D F1 pixel, PRISMA | 0.740 | 0.740 | OK |
| Hanoi | D F1 pixel, single date | 0.744 | 0.744 | OK |
| Hanoi | D F1 pixel, configs 2, 4, 5 | 0.43–0.54 | 0.43–0.54 | OK |
| Hanoi | F F1 pixel, PRISMA | 0.91 | 0.91 | OK |
| Hanoi | F F1 pixel, single date | 0.88 | 0.88 | OK |
| Hanoi | F F1 pixel, configs 2, 4, 5 | 0.69–0.76 | 0.69–0.76 | OK |
| Hanoi | weakest class for PRISMA (pixel) | 5 | 5 | OK |
| Hanoi | F1 pixel 5, PRISMA | 0.72 | 0.72 | OK |
| Hanoi | D composite precision pixel | 0.50 | 0.50 | OK |
| Hanoi | D composite recall pixel | 0.39 | 0.39 | OK |
| Hanoi | F recall pixel, configs 2, 4, 5 | 0.76–0.81 | 0.76–0.81 | OK |
| Hanoi | F precision pixel, configs 2, 4, 5 | 0.64–0.71 | 0.64–0.71 | OK |
| Hanoi | E precision pixel, all configs | 0.54–0.77 | 0.54–0.77 | OK |
| Hanoi | E recall pixel, all configs | 0.88–0.93 | 0.88–0.93 | OK |
| Hanoi | 8: precision > recall in every config (pixel) | yes | True | OK |
| Hanoi | PRISMA best polygon F1 for | 3, 4, 5, 8, F (+ tie on 6) | 3, 4, 5, 8, F | OK |
| Hanoi | 6 polygon F1: PRISMA vs AlphaEarth (tie) | 0.77 / 0.77 | 0.77 / 0.77 | OK |
| Hanoi | D F1 polygon, PRISMA and single | 0.72–0.75 | 0.72–0.75 | OK |
| Hanoi | D F1 polygon, configs 2, 4, 5 | 0.48–0.54 | 0.48–0.54 | OK |
| Hanoi | F F1 polygon, PRISMA and single | 0.85–0.92 | 0.85–0.92 | OK |
| Hanoi | F F1 polygon, configs 2, 4, 5 | 0.65–0.70 | 0.65–0.70 | OK |
| Hanoi | E F1 polygon, all configs | 0.91–0.96 | 0.91–0.96 | OK |
| Hanoi | E precision polygon, all configs | 0.93–0.98 | 0.93–0.98 | OK |
| Hanoi | 8 F1 PRISMA polygon | 0.82 | 0.82 | OK |
| Hanoi | 8 F1 PRISMA pixel | 0.91 | 0.91 | OK |
| Hanoi | 8: precision < recall in every config (polygon) | yes | True | OK |
| Hanoi | 8 PRISMA polygon precision / recall | 0.77 / 0.89 | 0.77 / 0.89 | OK |
| Hanoi | largest drop (macro-F1 pixel) | UCP | UCP | OK |
| Hanoi | UCP drop, macro-F1 pixel | 0.069 | 0.069 | OK |
| Hanoi | most useful PRISMA region | VIS | VIS | OK |
| Hanoi | VIS drop, macro-F1 pixel | 0.032 | 0.032 | OK |
| Hanoi | VIS drop, macro-F1 polygon | 0.028 | 0.028 | OK |
| Hanoi | NIR drop | not significant | none | OK |
| Hanoi | SWIR1 drop | not significant | none | OK |
| Hanoi | SWIR2 drop significant only in | OA pixel, macro_F1 polygon | OA pixel, macro_F1 polygon | OK |
| Hanoi | S1 drop significant only in | OA polygon | OA polygon | OK |
| Hanoi | SWIR2 drop, OA pixel | 0.002 | 0.002 | OK |
| Hanoi | SWIR2 drop, macro-F1 polygon | 0.003 | 0.003 | OK |
| Hanoi | S1 drop, OA polygon | 0.012 | 0.012 | OK |
| HCMC | best OA (pixel) | Config 4 | Config 4 | OK |
| HCMC | best macro-F1 (pixel) | Config 4 | Config 4 | OK |
| HCMC | best OA (polygon) | Config 4 | Config 4 | OK |
| HCMC | best macro-F1 (polygon) | Config 4 | Config 4 | OK |
| HCMC | AlphaEarth macro-F1 pixel | 0.665 | 0.665 | OK |
| HCMC | AlphaEarth macro-F1 polygon | 0.667 | 0.667 | OK |
| HCMC | PRISMA macro-F1 pixel | 0.635 | 0.635 | OK |
| HCMC | PRISMA macro-F1 polygon | 0.632 | 0.632 | OK |
| HCMC | TESSERA macro-F1 pixel | 0.628 | 0.628 | OK |
| HCMC | TESSERA macro-F1 polygon | 0.636 | 0.636 | OK |
| HCMC | S2 composite macro-F1 pixel | 0.607 | 0.607 | OK |
| HCMC | S2 composite macro-F1 polygon | 0.613 | 0.613 | OK |
| HCMC | S2 single date macro-F1 pixel | 0.581 | 0.581 | OK |
| HCMC | S2 single date macro-F1 polygon | 0.589 | 0.589 | OK |
| HCMC | UCPs only macro-F1 pixel | 0.472 | 0.472 | OK |
| HCMC | UCPs only macro-F1 polygon | 0.470 | 0.470 | OK |
| HCMC | Hanoi − HCMC macro-F1 pixel: smallest / largest | 0.12 (AlphaEarth) / 0.23 (S2 single) | 0.12 (AlphaEarth) / 0.23 (S2 single date) | OK |
| HCMC | Hanoi − HCMC OA pixel | 0.13–0.22 | 0.13–0.22 | OK |
| HCMC | every config less accurate than in Hanoi (pixel OA, macro-F1) | yes |  | OK |
| HCMC | HCMC classes | 14 | 14 | OK |
| HCMC | every config significantly better than UCPs | yes | True | OK |
| HCMC | AlphaEarth > config 1, four matrices | all four | macro-F1 pixel, macro-F1 polygon, OA pixel, OA polygon | OK |
| HCMC | AlphaEarth > config 2, four matrices | all four | macro-F1 pixel, macro-F1 polygon, OA pixel, OA polygon | OK |
| HCMC | AlphaEarth > PRISMA only in | OA polygon, macro-F1 polygon | macro-F1 polygon, OA polygon | OK |
| HCMC | AlphaEarth − PRISMA, OA polygon | +0.034 | 0.034 | OK |
| HCMC | AlphaEarth − PRISMA, macro-F1 polygon | +0.035 | 0.035 | OK |
| HCMC | AlphaEarth > TESSERA in all but macro-F1 polygon | OA pixel, OA polygon, macro-F1 pixel | macro-F1 pixel, OA pixel, OA polygon | OK |
| HCMC | PRISMA vs TESSERA | not significant | none | OK |
| HCMC | PRISMA > composite only in | macro-F1 pixel | macro-F1 pixel | OK |
| HCMC | PRISMA − composite, macro-F1 pixel | +0.028 | 0.028 | OK |
| HCMC | TESSERA > composite only in | macro-F1 pixel | macro-F1 pixel | OK |
| HCMC | TESSERA − composite, macro-F1 pixel | +0.020 | 0.020 | OK |
| HCMC | S2 single below configs 2–5 except composite in macro-F1 polygon | (2, macro-F1 polygon) | (2, macro-F1 polygon) | OK |
| HCMC | classes where AlphaEarth has the best pixel F1 | 9 | 9 | OK |
| HCMC | best pixel F1 for D | PRISMA | PRISMA | OK |
| HCMC | best pixel F1 for F | PRISMA | PRISMA | OK |
| HCMC | best pixel F1 for 5 | TESSERA | TESSERA | OK |
| HCMC | best pixel F1 for E | TESSERA | TESSERA | OK |
| HCMC | best pixel F1 for 2 | S2 composite | S2 composite | OK |
| HCMC | D F1 pixel, PRISMA | 0.77 | 0.77 | OK |
| HCMC | F F1 pixel, PRISMA | 0.72 | 0.72 | OK |
| HCMC | F1 pixel 4, max over configs | ≤ 0.31 | 0.31 | OK |
| HCMC | F1 pixel 9, max over configs | ≤ 0.43 | 0.43 | OK |
| HCMC | F1 pixel 5, max over configs | ≤ 0.49 | 0.49 | OK |
| HCMC | F1 pixel 1, max over configs | ≤ 0.50 | 0.50 | OK |
| HCMC | 4 recall pixel, all configs | 0.18–0.28 | 0.18–0.28 | OK |
| HCMC | 4: recall < precision in every config | yes | True | OK |
| HCMC | 1 precision pixel, all configs | 0.34–0.40 | 0.34–0.40 | OK |
| HCMC | 1 recall pixel, all configs | 0.46–0.67 | 0.46–0.67 | OK |
| HCMC | 9 precision and recall pixel, max | ≤ 0.46 | 0.46 | OK |
| HCMC | D precision / recall pixel, PRISMA | 0.77 / 0.77 | 0.77 / 0.77 | OK |
| HCMC | D precision / recall pixel, AlphaEarth | 0.74 / 0.70 | 0.74 / 0.70 | OK |
| HCMC | F precision pixel, all configs | 0.46–0.66 | 0.46–0.66 | OK |
| HCMC | F recall pixel, all configs | 0.55–0.80 | 0.55–0.80 | OK |
| HCMC | F: precision < recall in every config | yes | True | OK |
| HCMC | E precision pixel, embeddings | 0.81–0.85 | 0.81–0.85 | OK |
| HCMC | E: embeddings have the highest precision | 4, 5 | 5, 4 | OK |
| HCMC | E recall pixel, configs 1–5 | 0.59–0.69 | 0.59–0.69 | OK |
| HCMC | classes where AlphaEarth has the best polygon F1 | 7 | 7 | OK |
| HCMC | best polygon F1 for D | PRISMA | PRISMA | OK |
| HCMC | best polygon F1 for F | PRISMA | PRISMA | OK |
| HCMC | best polygon F1 for G | PRISMA | PRISMA | OK |
| HCMC | best polygon F1 for 5 | TESSERA | TESSERA | OK |
| HCMC | best polygon F1 for 6 | TESSERA | TESSERA | OK |
| HCMC | best polygon F1 for E | TESSERA | TESSERA | OK |
| HCMC | best polygon F1 for 2 | S2 composite | S2 composite | OK |
| HCMC | D F1 polygon, PRISMA | 0.76 | 0.76 | OK |
| HCMC | D F1 polygon, AlphaEarth | 0.73 | 0.73 | OK |
| HCMC | F F1 polygon, PRISMA | 0.80 | 0.80 | OK |
| HCMC | E F1 polygon, TESSERA | 0.78 | 0.78 | OK |
| HCMC | F1 polygon 4, max over configs | ≤ 0.33 | 0.33 | OK |
| HCMC | F1 polygon 9, max over configs | ≤ 0.46 | 0.46 | OK |
| HCMC | F1 polygon 5, max over configs | ≤ 0.48 | 0.48 | OK |
| HCMC | F precision / recall polygon, PRISMA | 0.79 / 0.82 | 0.79 / 0.82 | OK |
| HCMC | 1 precision polygon, all configs | 0.47–0.51 | 0.47–0.51 | OK |
| HCMC | 1 recall polygon, all configs | 0.43–0.63 | 0.43–0.63 | OK |
| HCMC | largest drop (macro-F1 pixel) | UCP | UCP | OK |
| HCMC | UCP drop, macro-F1 pixel | 0.047 | 0.047 | OK |
| HCMC | UCP drop, macro-F1 polygon | 0.040 | 0.040 | OK |
| HCMC | S1 drop significant in all four | all four | OA pixel, OA polygon, macro_F1 pixel, macro_F1 polygon | OK |
| HCMC | S1 drop, macro-F1 pixel | 0.013 | 0.013 | OK |
| HCMC | S1 drop, macro-F1 polygon | 0.013 | 0.013 | OK |
| HCMC | S1 drop, OA pixel | 0.011 | 0.011 | OK |
| HCMC | S1 drop, OA polygon | 0.012 | 0.012 | OK |
| HCMC | PRISMA regions with a significant macro-F1 drop | VIS | VIS | OK |
| HCMC | VIS drop, macro-F1 pixel | 0.010 | 0.010 | OK |
| HCMC | VIS drop, macro-F1 polygon | 0.007 | 0.007 | OK |
| HCMC | largest PRISMA drop | SWIR1 | SWIR1 | OK |
| HCMC | SWIR1 drop, macro-F1 pixel | 0.013 | 0.013 | OK |
| HCMC | SWIR1 drop, macro-F1 polygon | 0.012 | 0.012 | OK |
| HCMC | SWIR1 macro-F1 drop CIs include 0 | yes | significant: none | OK |
| HCMC | NIR drop | not significant | none | OK |
| HCMC | SWIR2 drop | not significant | none | OK |
| Comparison | Hanoi PRISMA − configs 1, 2, 4, 5, macro-F1 | 0.03–0.08 | 0.03–0.08 | OK |
| Comparison | Hanoi PRISMA significantly better than 1, 2, 4, 5 (macro-F1) | yes | True | OK |
| Comparison | HCMC composite − PRISMA, macro-F1 pixel | -0.028 | -0.028 | OK |
| Comparison | UCPs macro-F1, Hanoi (pixel) | 0.63 | 0.63 | OK |
| Comparison | UCPs macro-F1, HCMC (pixel) | 0.47 | 0.47 | OK |
| Comparison | UCP removal is the largest drop in both cities | yes |  | OK |
| Comparison | configs 1–5 − UCPs, macro-F1, both cities | 0.11–0.21 | 0.11–0.21 | OK |
| Comparison | best F1 for bare soil, Hanoi pixel | PRISMA | PRISMA | OK |
| Comparison | best F1 for bare soil, Hanoi polygon | PRISMA | PRISMA | OK |
| Comparison | best F1 for bare soil, Ho Chi Minh City pixel | PRISMA | PRISMA | OK |
| Comparison | best F1 for bare soil, Ho Chi Minh City polygon | PRISMA | PRISMA | OK |
| Comparison | HCMC D F1 PRISMA vs AlphaEarth (pixel / polygon) | 0.772 / 0.759 vs 0.720 / 0.734 | 0.772 / 0.759 vs 0.720 / 0.734 | OK |
| Comparison | Hanoi D F1 single vs PRISMA (pixel; polygon) | 0.744 vs 0.740; 0.746 vs 0.720 | 0.744 vs 0.740; 0.746 vs 0.720 | OK |
| Comparison | HCMC polygon F1 > 0.50 among 1, 4, 5, 9 | only 1 | 1 | OK |
| Comparison | HCMC compact high-rise polygon F1, AlphaEarth | 0.56 | 0.56 | OK |
| Comparison | HCMC compact high-rise polygon F1: best config | AlphaEarth | AlphaEarth | OK |
| Comparison | HCMC 1, 4, 5, 9 below pixel F1 0.50 whatever the input | all ≤ 0.50 | 1 0.50, 4 0.31, 5 0.49, 9 0.43 | OK |

## 3. Manuscript, chapters 3–4 (AG_manuscript/main.tex)

Every number quoted in Sections 3.1–4.6 and Tables datasets / configs, against the table that holds it (or its source file where no table is needed). NOT VERIFIABLE = no output in the repo holds the exact value; the bounds that can be computed are given. CHECK WORDING = the numbers are right but the sentence may need a qualifier.

| Sect. | Quantity | Manuscript | Computed | Table | Result |
|---|---|---|---|---|---|
| 3.1 | AOI area, Hanoi (km²) | 907 | 907 | D2a | OK |
| 3.1 | AOI area, Ho Chi Minh City (km²) | 920 | 920 | D2a | OK |
| 3.2 | Hanoi same-day S2: AOI covered (%) | 100 | 100 | D1 | OK |
| 3.2 | Hanoi same-day S2: cloud (%) | 0.00 | 0.0013 | D1 | OK |
| 3.2 | Hanoi same-day S2: cloud shadow (%) | 0.00 | 0 | D1 | OK |
| 3.2 | HCMC S2 single date | 2025-01-31 | 2025-01-31 | D1 | OK |
| 3.2 | HCMC S2 single date: days before PRISMA | 47 | 47 | D1 | OK |
| 3.2 | HCMC: clearest image covering the AOI within 60 days | 2025-01-31 | 2025-01-31 | D1 | OK |
| 3.2 | HCMC 2025-01-31: cloud (%) | 0.25 | 0.2466 | D1 | OK |
| 3.2 | HCMC 2025-01-31: cloud shadow (%) | 0.05 | 0.0468 | D1 | OK |
| 3.2 | HCMC: only other usable image (whole AOI, < 5 % cloud) | 2025-02-05 | 2025-02-05 | D1 | OK |
| 3.2 | HCMC 2025-02-05: days closer to PRISMA | 5 | 5 | D1 | OK |
| 3.2 | HCMC 2025-02-05: cloud (%) | 3.7 | 3.749 | D1 | OK |
| 3.2 | HCMC 2025-02-05: cloud shadow (%) | 3.4 | 3.396 | D1 | OK |
| 3.2 | S2 acquisitions 2025, Hanoi | 86 | 86 | D3 | OK |
| 3.2 | S2 acquisitions 2025, Ho Chi Minh City | 171 | 171 | D3 | OK |
| 3.2 | Hanoi: pixels with 10–19 valid observations (%) | 97.6 | 97.58 | D2b | OK |
| 3.2 | HCMC: pixels with ≥ 20 valid observations (%) | 89.9 | 89.85 | D2b | OK |
| 3.2 | Hanoi: pixels with < 5 observations (% of AOI) | 0.003 | 0.00288 | D2a | OK |
| 3.2 | HCMC: pixels with < 5 observations | 0 | 0 | D2a | OK |
| 3.2 | Hanoi: pixels with valid data in 5–8 months (%) | 97.2 | 97.23 | D2b | OK |
| 3.2 | HCMC: pixels with valid data in 11 or 12 months (%) | 87.5 | 87.49 | D2b | OK |
| 3.2 | Hanoi: January + November share of all valid observations (%) | 53 | 52.98 | D3 | OK |
| 3.2 | Hanoi Feb: AOI share with any valid observation (%) | < 5 | 4.06 | D7 | OK |
| 3.2 | Hanoi Mar: AOI share with any valid observation (%) | < 5 | 0.00 | D7 | OK |
| 3.2 | Hanoi Jul: AOI share with any valid observation (%) | < 5 | 0.30 | D7 | OK |
| 3.2 | Hanoi: months with < 5 % of the AOI valid | Feb, Mar, Jul | Feb, Mar, Jul | D7 | OK |
| 3.2 | HCMC Sep: AOI share with any valid observation (%) | 56 | 56.12 | D7 | OK |
| 3.2 | HCMC other months: AOI share with any valid observation, minimum (%) | ≥ 87 | 87.42 (Jul) | D7 | OK |
| 3.2 | Hanoi: pixels with valid data in ≤ 3 months (%) | 0.06 | 0.0567 | D2a | OK |
| 3.2 | HCMC: pixels with valid data in ≤ 3 months | 0 | 0 | D2a | OK |
| 3.2 | S1 acquisitions, Hanoi | 27 | 27 | D4 | OK |
| 3.2 | S1: every pixel observed in each acquisition, Hanoi | 27: 100.00 % | 27: 100.00 % | no table (a3 s1_per_month.md) | OK |
| 3.2 | S1 acquisitions, Ho Chi Minh City | 30 | 30 | D4 | OK |
| 3.2 | S1: every pixel observed in each acquisition, Ho Chi Minh City | 30: 100.00 % | 30: 100.00 % | no table (a3 s1_per_month.md) | OK |
| 3.2 | S1 HCMC: acquisitions per month | 2–3 | 2–3 | D4 | OK |
| 3.2 | S1 Hanoi: May / June | 1 / 0 | 1 / 0 | D4 | OK |
| 3.2 | S1 Hanoi: other months | 2–3 | 2–3 | D4 | OK |
| 3.3 | Polygons, Hanoi | 268 | 268 | R1 | OK |
| 3.3 | Classes, Hanoi | 10 | 10 | R1 | OK |
| 3.3 | Hanoi: fewest polygons | 13 (LCZ 4) | 13 (LCZ 4) | R1 | OK |
| 3.3 | Hanoi: most polygons | 64 (LCZ E) | 64 (LCZ E) | R1 | OK |
| 3.3 | Hanoi: second most polygons | 60 (LCZ 3) | 60 (LCZ 3) | R1 | OK |
| 3.3 | Valid pixels, Hanoi | 29,046 | 29046 | R1 | OK |
| 3.3 | Hanoi: class with most pixels | G: 7,350 | G: 7,350 | R1 | OK |
| 3.3 | Polygons, Ho Chi Minh City | 207 | 207 | R1 | OK |
| 3.3 | Classes, Ho Chi Minh City | 14 | 14 | R1 | OK |
| 3.3 | Ho Chi Minh City: fewest polygons | 10 (LCZ E) | 10 (LCZ E) | R1 | OK |
| 3.3 | Ho Chi Minh City: most polygons | 36 (LCZ 3) | 36 (LCZ 3) | R1 | OK |
| 3.3 | Valid pixels, Ho Chi Minh City | 43,110 | 43110 | R1 | OK |
| 3.3 | Ho Chi Minh City: class with most pixels | G: 6,493 | G: 6,493 | R1 | OK |
| 3.3 | HCMC LCZ F: polygons | 12 | 12 | R4a | OK |
| 3.3 | HCMC LCZ F: green on 2025-01-31, bare on PRISMA date | 6 | 6 | R4a | OK |
| 3.3 | HCMC changed F polygons: NDVI on 2025-01-31 | 0.80–0.88 | 0.80–0.88 (0.800–0.882) | R4b | OK |
| 3.3 | HCMC changed F polygons: NDVI on PRISMA date | 0.37–0.48 | 0.37–0.48 (exact 0.3674–0.4754) | R4b | OK |
| 3.3 | HCMC: no land-cover change in the other classes | none | D Low plants: 2 polygons |adj| > 0.20 (2 down); G Water: 5 polygons |adj| > 0.20 (0 down) | R4a | CHECK WORDING |
| 4.1 | Median distance to nearest same-class polygon in another fold, Hanoi (km) | 1.9 | 1.893 | R3 | OK |
| 4.1 | Polygons closer than 500 m, Hanoi (%) | < 10 | 7.5 | R3 | OK |
| 4.1 | Median distance to nearest same-class polygon in another fold, Ho Chi Minh City (km) | 2.1 | 2.141 | R3 | OK |
| 4.1 | Polygons closer than 500 m, Ho Chi Minh City (%) | < 10 | 9.2 | R3 | OK |
| 4.1 | Removed by the common valid mask, Hanoi | 853 | 853 | R2 | OK |
| 4.1 | Reference pixels before the mask, Hanoi | 29,899 | 29899 | R2 | OK |
| 4.1 | Training sample, Hanoi | 10,673 | 10673 | R2 | OK |
| 4.1 | Removed by the common valid mask, Ho Chi Minh City | 267 | 267 | R2 | OK |
| 4.1 | Reference pixels before the mask, Ho Chi Minh City | 43,377 | 43377 | R2 | OK |
| 4.1 | Training sample, Ho Chi Minh City | 10,284 | 10284 | R2 | OK |
| 4.2 | Median remaining PRISMA–S2 shift, max over cities and quadrants (px) | 0.07 | 0.07 | no table (a4 shift.md) | OK |
| 4.2 | PRISMA bands removed | 52 | 52 | D5 | OK |
| 4.2 | PRISMA bands kept | 187 | 187 | D5 | OK |
| 3.2 | PRISMA bands in the cube (Table datasets) | 239 | 239 | D5 note | OK |
| 4.2 | Removed ranges (nm) | 1350–1459, 1804–2045, 2449–2497 | 1350–1459, 1804–2045, 2449–2497 | D5 source (prisma_bands.csv) | OK |
| 4.2 | PRISMA empty bands removed | 5 | 5 | D5 source (prisma_bands.csv) | OK |
| 4.2 | VIS region (nm) | 400–700 | 407.0–694.1 | D5 | OK |
| 4.2 | NIR region (nm) | 700–1000 | 703.7–998.9 | D5 | OK |
| 4.2 | SWIR1 region (nm) | 1000–1800 | 1008.6–1794.0 | D5 | OK |
| 4.2 | SWIR2 region (nm) | 2045–2445 | 2053.0–2442.4 | D5 | OK |
| 4.2 | PCs in the final model VIS/NIR/SWIR1/SWIR2, Hanoi | 2/3/2/1 | 2/3/2/1 | D5 | OK |
| 4 | Table configs: Config 3 predictors (final model), Hanoi | 15 | 15 | D5 (+ 2 S1 + 5 UCPs) | OK |
| 4.2 | PCs in the final model VIS/NIR/SWIR1/SWIR2, Ho Chi Minh City | 2/3/2/1 | 2/3/2/1 | D5 | OK |
| 4 | Table configs: Config 3 predictors (final model), Ho Chi Minh City | 15 | 15 | D5 (+ 2 S1 + 5 UCPs) | OK |
| 4 | Table configs: Config 0 predictors | 5 | 5 | no table (data/processed/ref_*.npy) | OK |
| 4 | Table configs: Config 1 predictors | 16 | 16 | no table (data/processed/ref_*.npy) | OK |
| 4 | Table configs: Config 2 predictors | 25 | 25 | no table (data/processed/ref_*.npy) | OK |
| 4 | Table configs: Config 4 predictors | 69 | 69 | no table (data/processed/ref_*.npy) | OK |
| 4 | Table configs: Config 5 predictors | 133 | 133 | no table (data/processed/ref_*.npy) | OK |
| 4.2 | S2 composite predictors | 18 | 18 | no table (data/processed/ref_s2_comp.npy) | OK |
| 4.4 | Map coverage, Hanoi Config 0 (% of AOI) | 100 (complete) | 100.000 (0 unclassified px) | D6 | OK |
| 4.4 | Map coverage, Hanoi Config 1 (% of AOI) | 100 (complete) | 99.975 (248 unclassified px) | D6 | MISMATCH |
| 4.4 | Map coverage, Hanoi Config 2 (% of AOI) | 100 (complete) | 100.000 (0 unclassified px) | D6 | OK |
| 4.4 | Map coverage, Hanoi Config 3 (% of AOI) | 100 (complete) | 100.000 (0 unclassified px) | D6 | OK |
| 4.4 | Map coverage, Hanoi Config 4 (% of AOI) | 100 (complete) | 100.000 (0 unclassified px) | D6 | OK |
| 4.4 | Map coverage, Hanoi Config 5 (% of AOI) | 97.4 | 97.383 (26372 unclassified px) | D6 | OK |
| 4.4 | Map coverage, Ho Chi Minh City Config 0 (% of AOI) | 100 (complete) | 100.000 (0 unclassified px) | D6 | OK |
| 4.4 | Map coverage, Ho Chi Minh City Config 1 (% of AOI) | 99.8 | 99.818 (1865 unclassified px) | D6 | OK |
| 4.4 | Map coverage, Ho Chi Minh City Config 2 (% of AOI) | 100 (complete) | 100.000 (0 unclassified px) | D6 | OK |
| 4.4 | Map coverage, Ho Chi Minh City Config 3 (% of AOI) | 100 (complete) | 100.000 (0 unclassified px) | D6 | OK |
| 4.4 | Map coverage, Ho Chi Minh City Config 4 (% of AOI) | 100 (complete) | 100.000 (0 unclassified px) | D6 | OK |
| 4.4 | Map coverage, Ho Chi Minh City Config 5 (% of AOI) | 99.9 | 99.877 (1255 unclassified px) | D6 | OK |

**Table numbering.** Data availability: "sources cited in Table 5"; Table 5 is `tab:configs`, the datasets table (`tab:datasets`) is Table 4. MISMATCH.

**Repository README.** 'PRISMA zero values', Hanoi: "6,690 of 7,350 LCZ G pixels, 20 zero bands"; reference pixels (data/processed/hanoi/ref_prisma.npy, R1): 6,690 of 7,350 LCZ G pixels, 20 zero bands. OK.

**Repository README.** 'PRISMA zero values', HCMC: "2,921 of 6,493 LCZ G pixels, 0.9 zero bands"; reference pixels (data/processed/hcmc/ref_prisma.npy, R1): 2,921 of 6,493 LCZ G pixels, 0.9 zero bands. OK.
