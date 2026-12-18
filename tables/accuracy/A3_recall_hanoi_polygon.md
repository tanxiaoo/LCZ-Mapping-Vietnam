# A3. Hanoi: per-class recall (producer's accuracy), polygon-balanced

Pooled out-of-fold predictions of the nested spatial CV (5 folds, 2 km blocks); 95 % CI from a 1,000-replicate 2 km block bootstrap. Pixel-based: every test pixel counts once; polygon-balanced: each pixel weighted by 1 / valid pixels of its polygon. Configs: 0 = UCPs only; 1 = S2 single date + S1 + UCPs; 2 = S2 median + IQR + S1 + UCPs; 3 = PRISMA + S1 + UCPs; 4 = AlphaEarth + UCPs; 5 = TESSERA + UCPs. Bold = best per class.

Source: scripts/07_run_configs.py → results/<city>/extra/accuracy_config<k>.csv. Manuscript: 4.5; Sect. 5 (in revision).

Exact values: [A3_recall_hanoi_polygon.csv](A3_recall_hanoi_polygon.csv).

| LCZ                  | 0 UCPs only       | 1 S2 single date      | 2 S2 composite    | 3 PRISMA              | 4 AlphaEarth          | 5 TESSERA             |
|:---------------------|:------------------|:----------------------|:------------------|:----------------------|:----------------------|:----------------------|
| 3 Compact low-rise   | 0.76 [0.68, 0.82] | 0.90 [0.86, 0.93]     | 0.91 [0.87, 0.94] | **0.95 [0.93, 0.97]** | 0.94 [0.91, 0.97]     | 0.93 [0.90, 0.96]     |
| 4 Open high-rise     | 0.72 [0.57, 0.85] | 0.73 [0.64, 0.82]     | 0.74 [0.66, 0.81] | 0.77 [0.72, 0.83]     | 0.75 [0.64, 0.84]     | **0.78 [0.71, 0.84]** |
| 5 Open mid-rise      | 0.51 [0.40, 0.62] | 0.71 [0.62, 0.78]     | 0.69 [0.58, 0.78] | **0.75 [0.65, 0.83]** | 0.70 [0.54, 0.83]     | 0.73 [0.59, 0.84]     |
| 6 Open low-rise      | 0.63 [0.49, 0.75] | 0.76 [0.67, 0.83]     | 0.73 [0.62, 0.82] | 0.74 [0.64, 0.83]     | **0.78 [0.62, 0.89]** | 0.74 [0.62, 0.83]     |
| 8 Large low-rise     | 0.59 [0.54, 0.63] | 0.82 [0.74, 0.89]     | 0.84 [0.76, 0.90] | **0.89 [0.79, 0.96]** | 0.82 [0.74, 0.89]     | 0.83 [0.74, 0.90]     |
| B Scattered trees    | 0.80 [0.72, 0.88] | 0.80 [0.64, 0.91]     | 0.79 [0.63, 0.91] | **0.82 [0.66, 0.94]** | 0.80 [0.63, 0.93]     | 0.80 [0.64, 0.92]     |
| D Low plants         | 0.41 [0.31, 0.52] | **0.74 [0.57, 0.88]** | 0.46 [0.26, 0.67] | 0.70 [0.51, 0.87]     | 0.58 [0.39, 0.77]     | 0.54 [0.37, 0.71]     |
| E Bare rock or paved | 0.88 [0.81, 0.93] | 0.91 [0.87, 0.95]     | 0.90 [0.86, 0.95] | 0.92 [0.88, 0.96]     | **0.94 [0.89, 0.97]** | 0.93 [0.89, 0.97]     |
| F Bare soil or sand  | 0.38 [0.30, 0.46] | 0.91 [0.85, 0.97]     | 0.70 [0.52, 0.85] | **0.96 [0.90, 0.99]** | 0.68 [0.42, 0.92]     | 0.72 [0.50, 0.94]     |
| G Water              | 0.86 [0.73, 0.97] | **1.00 [1.00, 1.00]** | 1.00 [1.00, 1.00] | 0.99 [0.98, 1.00]     | 0.96 [0.87, 1.00]     | 0.96 [0.86, 1.00]     |
