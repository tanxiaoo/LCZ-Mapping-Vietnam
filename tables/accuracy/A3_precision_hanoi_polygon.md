# A3. Hanoi: per-class precision (user's accuracy), polygon-balanced

Pooled out-of-fold predictions of the nested spatial CV (5 folds, 2 km blocks); 95 % CI from a 1,000-replicate 2 km block bootstrap. Pixel-based: every test pixel counts once; polygon-balanced: each pixel weighted by 1 / valid pixels of its polygon. Configs: 0 = UCPs only; 1 = S2 single date + S1 + UCPs; 2 = S2 median + IQR + S1 + UCPs; 3 = PRISMA + S1 + UCPs; 4 = AlphaEarth + UCPs; 5 = TESSERA + UCPs. Bold = best per class.

Source: scripts/07_run_configs.py → results/<city>/extra/accuracy_config<k>.csv. Manuscript: 4.5; Sect. 5 (in revision).

Exact values: [A3_precision_hanoi_polygon.csv](A3_precision_hanoi_polygon.csv).

| LCZ                  | 0 UCPs only       | 1 S2 single date      | 2 S2 composite        | 3 PRISMA              | 4 AlphaEarth          | 5 TESSERA             |
|:---------------------|:------------------|:----------------------|:----------------------|:----------------------|:----------------------|:----------------------|
| 3 Compact low-rise   | 0.86 [0.79, 0.91] | **0.92 [0.87, 0.95]** | 0.91 [0.85, 0.95]     | 0.92 [0.86, 0.96]     | 0.91 [0.85, 0.95]     | 0.91 [0.86, 0.95]     |
| 4 Open high-rise     | 0.74 [0.53, 0.88] | 0.75 [0.56, 0.87]     | 0.78 [0.62, 0.89]     | **0.84 [0.70, 0.93]** | 0.75 [0.53, 0.91]     | 0.78 [0.59, 0.93]     |
| 5 Open mid-rise      | 0.48 [0.31, 0.64] | 0.70 [0.53, 0.80]     | 0.72 [0.55, 0.82]     | **0.78 [0.64, 0.87]** | 0.71 [0.53, 0.82]     | 0.75 [0.58, 0.85]     |
| 6 Open low-rise      | 0.48 [0.26, 0.64] | 0.69 [0.47, 0.83]     | 0.68 [0.46, 0.82]     | **0.80 [0.60, 0.90]** | 0.76 [0.54, 0.88]     | 0.74 [0.53, 0.86]     |
| 8 Large low-rise     | 0.50 [0.33, 0.62] | 0.75 [0.60, 0.84]     | 0.72 [0.56, 0.83]     | 0.77 [0.63, 0.87]     | **0.82 [0.68, 0.91]** | 0.77 [0.61, 0.87]     |
| B Scattered trees    | 0.77 [0.62, 0.87] | 0.84 [0.72, 0.93]     | 0.82 [0.68, 0.92]     | 0.83 [0.70, 0.93]     | **0.87 [0.75, 0.95]** | 0.83 [0.68, 0.93]     |
| D Low plants         | 0.35 [0.22, 0.51] | **0.75 [0.59, 0.86]** | 0.51 [0.30, 0.68]     | 0.74 [0.57, 0.88]     | 0.50 [0.29, 0.72]     | 0.52 [0.31, 0.72]     |
| E Bare rock or paved | 0.93 [0.88, 0.97] | 0.96 [0.93, 0.98]     | 0.96 [0.92, 0.98]     | 0.97 [0.95, 0.99]     | 0.97 [0.95, 0.99]     | **0.98 [0.97, 0.99]** |
| F Bare soil or sand  | 0.41 [0.21, 0.59] | 0.80 [0.58, 0.96]     | 0.60 [0.36, 0.85]     | **0.89 [0.72, 0.99]** | 0.67 [0.46, 0.90]     | 0.68 [0.46, 0.88]     |
| G Water              | 0.93 [0.81, 0.99] | 1.00 [0.99, 1.00]     | **1.00 [0.99, 1.00]** | 1.00 [0.99, 1.00]     | 0.99 [0.98, 1.00]     | 0.98 [0.94, 1.00]     |
