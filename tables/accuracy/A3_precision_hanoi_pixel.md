# A3. Hanoi: per-class precision (user's accuracy), pixel-based

Pooled out-of-fold predictions of the nested spatial CV (5 folds, 2 km blocks); 95 % CI from a 1,000-replicate 2 km block bootstrap. Pixel-based: every test pixel counts once; polygon-balanced: each pixel weighted by 1 / valid pixels of its polygon. Configs: 0 = UCPs only; 1 = S2 single date + S1 + UCPs; 2 = S2 median + IQR + S1 + UCPs; 3 = PRISMA + S1 + UCPs; 4 = AlphaEarth + UCPs; 5 = TESSERA + UCPs. Bold = best per class.

Source: scripts/07_run_configs.py → results/<city>/extra/accuracy_config<k>.csv. Manuscript: 4.5; Sect. 5 (in revision).

Exact values: [A3_precision_hanoi_pixel.csv](A3_precision_hanoi_pixel.csv).

| LCZ                  | 0 UCPs only       | 1 S2 single date   | 2 S2 composite        | 3 PRISMA              | 4 AlphaEarth          | 5 TESSERA             |
|:---------------------|:------------------|:-------------------|:----------------------|:----------------------|:----------------------|:----------------------|
| 3 Compact low-rise   | 0.82 [0.73, 0.89] | 0.91 [0.85, 0.95]  | 0.89 [0.83, 0.94]     | **0.92 [0.87, 0.96]** | 0.91 [0.85, 0.95]     | 0.90 [0.84, 0.94]     |
| 4 Open high-rise     | 0.77 [0.52, 0.90] | 0.79 [0.55, 0.91]  | 0.80 [0.57, 0.93]     | **0.83 [0.61, 0.94]** | 0.73 [0.46, 0.92]     | 0.79 [0.56, 0.94]     |
| 5 Open mid-rise      | 0.39 [0.22, 0.56] | 0.62 [0.42, 0.77]  | 0.62 [0.42, 0.78]     | **0.70 [0.49, 0.84]** | 0.60 [0.38, 0.77]     | 0.64 [0.43, 0.80]     |
| 6 Open low-rise      | 0.54 [0.30, 0.70] | 0.73 [0.51, 0.85]  | 0.75 [0.53, 0.87]     | **0.83 [0.64, 0.93]** | 0.82 [0.62, 0.92]     | 0.79 [0.58, 0.90]     |
| 8 Large low-rise     | 0.74 [0.55, 0.84] | 0.91 [0.82, 0.95]  | 0.91 [0.81, 0.95]     | 0.93 [0.85, 0.97]     | **0.94 [0.86, 0.98]** | 0.91 [0.81, 0.95]     |
| B Scattered trees    | 0.70 [0.49, 0.86] | 0.80 [0.64, 0.91]  | 0.78 [0.61, 0.91]     | 0.78 [0.60, 0.91]     | **0.83 [0.68, 0.93]** | 0.80 [0.62, 0.92]     |
| D Low plants         | 0.34 [0.20, 0.53] | 0.75 [0.52, 0.89]  | 0.50 [0.29, 0.69]     | **0.77 [0.55, 0.91]** | 0.56 [0.33, 0.77]     | 0.58 [0.34, 0.77]     |
| E Bare rock or paved | 0.54 [0.38, 0.72] | 0.67 [0.49, 0.86]  | 0.70 [0.52, 0.87]     | 0.75 [0.60, 0.89]     | 0.67 [0.47, 0.87]     | **0.77 [0.59, 0.92]** |
| F Bare soil or sand  | 0.42 [0.21, 0.62] | 0.86 [0.68, 0.97]  | 0.64 [0.38, 0.88]     | **0.90 [0.74, 0.99]** | 0.69 [0.44, 0.93]     | 0.71 [0.47, 0.92]     |
| G Water              | 0.98 [0.95, 1.00] | 1.00 [1.00, 1.00]  | **1.00 [1.00, 1.00]** | 1.00 [1.00, 1.00]     | 1.00 [0.99, 1.00]     | 1.00 [0.99, 1.00]     |
