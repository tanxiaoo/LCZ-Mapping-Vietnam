# A3. Hanoi: per-class F1-score, pixel-based

Pooled out-of-fold predictions of the nested spatial CV (5 folds, 2 km blocks); 95 % CI from a 1,000-replicate 2 km block bootstrap. Pixel-based: every test pixel counts once; polygon-balanced: each pixel weighted by 1 / valid pixels of its polygon. Configs: 0 = UCPs only; 1 = S2 single date + S1 + UCPs; 2 = S2 median + IQR + S1 + UCPs; 3 = PRISMA + S1 + UCPs; 4 = AlphaEarth + UCPs; 5 = TESSERA + UCPs. Bold = best per class.

Source: scripts/07_run_configs.py → results/<city>/extra/accuracy_config<k>.csv. Manuscript: 4.5; Sect. 5 (in revision).

Exact values: [A3_f1_hanoi_pixel.csv](A3_f1_hanoi_pixel.csv).

| LCZ                  | 0 UCPs only       | 1 S2 single date      | 2 S2 composite    | 3 PRISMA              | 4 AlphaEarth          | 5 TESSERA             |
|:---------------------|:------------------|:----------------------|:------------------|:----------------------|:----------------------|:----------------------|
| 3 Compact low-rise   | 0.78 [0.71, 0.83] | 0.90 [0.87, 0.93]     | 0.90 [0.87, 0.93] | **0.93 [0.90, 0.96]** | 0.92 [0.89, 0.95]     | 0.91 [0.88, 0.94]     |
| 4 Open high-rise     | 0.75 [0.58, 0.83] | 0.77 [0.63, 0.84]     | 0.77 [0.63, 0.84] | **0.80 [0.67, 0.85]** | 0.75 [0.56, 0.86]     | 0.77 [0.64, 0.84]     |
| 5 Open mid-rise      | 0.45 [0.30, 0.56] | 0.66 [0.51, 0.75]     | 0.65 [0.50, 0.75] | **0.72 [0.58, 0.81]** | 0.63 [0.45, 0.76]     | 0.67 [0.49, 0.79]     |
| 6 Open low-rise      | 0.58 [0.39, 0.69] | 0.75 [0.59, 0.83]     | 0.74 [0.59, 0.82] | 0.80 [0.67, 0.86]     | **0.81 [0.65, 0.88]** | 0.78 [0.63, 0.85]     |
| 8 Large low-rise     | 0.64 [0.55, 0.68] | 0.85 [0.81, 0.87]     | 0.86 [0.82, 0.89] | **0.91 [0.86, 0.93]** | 0.85 [0.80, 0.89]     | 0.87 [0.80, 0.90]     |
| B Scattered trees    | 0.75 [0.60, 0.85] | 0.81 [0.69, 0.89]     | 0.80 [0.67, 0.89] | 0.81 [0.69, 0.90]     | **0.82 [0.70, 0.90]** | 0.81 [0.69, 0.89]     |
| D Low plants         | 0.35 [0.25, 0.45] | **0.74 [0.56, 0.86]** | 0.43 [0.28, 0.59] | 0.74 [0.55, 0.87]     | 0.53 [0.35, 0.69]     | 0.54 [0.36, 0.67]     |
| E Bare rock or paved | 0.67 [0.52, 0.80] | 0.77 [0.63, 0.89]     | 0.78 [0.65, 0.88] | 0.83 [0.72, 0.91]     | 0.78 [0.62, 0.90]     | **0.83 [0.71, 0.92]** |
| F Bare soil or sand  | 0.41 [0.27, 0.51] | 0.88 [0.77, 0.94]     | 0.69 [0.47, 0.84] | **0.91 [0.82, 0.98]** | 0.73 [0.53, 0.88]     | 0.76 [0.55, 0.89]     |
| G Water              | 0.97 [0.94, 0.99] | **1.00 [1.00, 1.00]** | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00]     | 1.00 [0.99, 1.00]     | 1.00 [0.98, 1.00]     |
