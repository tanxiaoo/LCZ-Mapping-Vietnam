# A1. Hanoi: overall accuracy and macro-F1 per configuration

Pooled out-of-fold predictions of the nested spatial CV (5 folds, 2 km blocks); 95 % CI from a 1,000-replicate 2 km block bootstrap. Pixel-based: every test pixel counts once; polygon-balanced: each pixel weighted by 1 / valid pixels of its polygon. Configs: 0 = UCPs only; 1 = S2 single date + S1 + UCPs; 2 = S2 median + IQR + S1 + UCPs; 3 = PRISMA + S1 + UCPs; 4 = AlphaEarth + UCPs; 5 = TESSERA + UCPs. Bold = best per column.

Source: scripts/07_run_configs.py → results/<city>/extra/accuracy_config<k>.csv. Manuscript: 4.5; Sect. 5 (in revision).

Exact values: [A1_oa_macrof1_hanoi.csv](A1_oa_macrof1_hanoi.csv).

| config           | OA (pixel)               | macro-F1 (pixel)         | OA (polygon)             | macro-F1 (polygon)       |
|:-----------------|:-------------------------|:-------------------------|:-------------------------|:-------------------------|
| 0 UCPs only      | 0.712 [0.664, 0.761]     | 0.635 [0.594, 0.666]     | 0.715 [0.675, 0.754]     | 0.647 [0.608, 0.674]     |
| 1 S2 single date | 0.866 [0.837, 0.894]     | 0.813 [0.773, 0.840]     | 0.857 [0.833, 0.881]     | 0.820 [0.786, 0.843]     |
| 2 S2 composite   | 0.838 [0.798, 0.872]     | 0.763 [0.719, 0.795]     | 0.826 [0.795, 0.859]     | 0.771 [0.729, 0.804]     |
| 3 PRISMA         | **0.894 [0.865, 0.918]** | **0.844 [0.803, 0.871]** | **0.884 [0.858, 0.909]** | **0.851 [0.813, 0.878]** |
| 4 AlphaEarth     | 0.850 [0.811, 0.886]     | 0.782 [0.734, 0.823]     | 0.847 [0.811, 0.879]     | 0.794 [0.745, 0.833]     |
| 5 TESSERA        | 0.856 [0.819, 0.888]     | 0.794 [0.748, 0.824]     | 0.846 [0.816, 0.877]     | 0.794 [0.747, 0.827]     |
