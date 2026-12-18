# A1. Ho Chi Minh City: overall accuracy and macro-F1 per configuration

Pooled out-of-fold predictions of the nested spatial CV (5 folds, 2 km blocks); 95 % CI from a 1,000-replicate 2 km block bootstrap. Pixel-based: every test pixel counts once; polygon-balanced: each pixel weighted by 1 / valid pixels of its polygon. Configs: 0 = UCPs only; 1 = S2 single date + S1 + UCPs; 2 = S2 median + IQR + S1 + UCPs; 3 = PRISMA + S1 + UCPs; 4 = AlphaEarth + UCPs; 5 = TESSERA + UCPs. Bold = best per column.

Source: scripts/07_run_configs.py → results/<city>/extra/accuracy_config<k>.csv. Manuscript: 4.5; Sect. 5 (in revision).

Exact values: [A1_oa_macrof1_hcmc.csv](A1_oa_macrof1_hcmc.csv).

| config           | OA (pixel)               | macro-F1 (pixel)         | OA (polygon)             | macro-F1 (polygon)       |
|:-----------------|:-------------------------|:-------------------------|:-------------------------|:-------------------------|
| 0 UCPs only      | 0.541 [0.470, 0.609]     | 0.472 [0.424, 0.502]     | 0.506 [0.465, 0.555]     | 0.470 [0.421, 0.498]     |
| 1 S2 single date | 0.645 [0.584, 0.704]     | 0.581 [0.534, 0.607]     | 0.618 [0.575, 0.665]     | 0.589 [0.546, 0.614]     |
| 2 S2 composite   | 0.668 [0.601, 0.727]     | 0.607 [0.554, 0.636]     | 0.641 [0.600, 0.683]     | 0.613 [0.563, 0.639]     |
| 3 PRISMA         | 0.694 [0.632, 0.752]     | 0.635 [0.582, 0.667]     | 0.655 [0.610, 0.701]     | 0.632 [0.587, 0.655]     |
| 4 AlphaEarth     | **0.718 [0.659, 0.776]** | **0.665 [0.608, 0.702]** | **0.689 [0.645, 0.740]** | **0.667 [0.616, 0.701]** |
| 5 TESSERA        | 0.683 [0.618, 0.744]     | 0.628 [0.578, 0.659]     | 0.661 [0.620, 0.706]     | 0.636 [0.590, 0.664]     |
