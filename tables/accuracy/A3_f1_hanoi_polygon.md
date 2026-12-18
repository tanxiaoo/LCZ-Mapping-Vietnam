# A3. Hanoi: per-class F1-score, polygon-balanced

Pooled out-of-fold predictions of the nested spatial CV (5 folds, 2 km blocks); 95 % CI from a 1,000-replicate 2 km block bootstrap. Pixel-based: every test pixel counts once; polygon-balanced: each pixel weighted by 1 / valid pixels of its polygon. Configs: 0 = UCPs only; 1 = S2 single date + S1 + UCPs; 2 = S2 median + IQR + S1 + UCPs; 3 = PRISMA + S1 + UCPs; 4 = AlphaEarth + UCPs; 5 = TESSERA + UCPs. Bold = best per class.

Source: scripts/07_run_configs.py → results/<city>/extra/accuracy_config<k>.csv. Manuscript: 4.5; Sect. 5 (in revision).

Exact values: [A3_f1_hanoi_polygon.csv](A3_f1_hanoi_polygon.csv).

| LCZ                  | 0 UCPs only       | 1 S2 single date      | 2 S2 composite        | 3 PRISMA              | 4 AlphaEarth          | 5 TESSERA             |
|:---------------------|:------------------|:----------------------|:----------------------|:----------------------|:----------------------|:----------------------|
| 3 Compact low-rise   | 0.80 [0.74, 0.85] | 0.91 [0.88, 0.94]     | 0.91 [0.87, 0.94]     | **0.93 [0.90, 0.96]** | 0.92 [0.89, 0.95]     | 0.92 [0.89, 0.95]     |
| 4 Open high-rise     | 0.73 [0.57, 0.83] | 0.74 [0.62, 0.81]     | 0.76 [0.66, 0.82]     | **0.81 [0.72, 0.86]** | 0.75 [0.61, 0.84]     | 0.78 [0.66, 0.85]     |
| 5 Open mid-rise      | 0.50 [0.37, 0.59] | 0.70 [0.59, 0.77]     | 0.70 [0.59, 0.78]     | **0.77 [0.67, 0.83]** | 0.70 [0.56, 0.80]     | 0.74 [0.61, 0.83]     |
| 6 Open low-rise      | 0.55 [0.36, 0.66] | 0.72 [0.56, 0.81]     | 0.70 [0.54, 0.80]     | 0.77 [0.64, 0.84]     | **0.77 [0.60, 0.86]** | 0.74 [0.59, 0.82]     |
| 8 Large low-rise     | 0.54 [0.42, 0.61] | 0.78 [0.69, 0.84]     | 0.77 [0.66, 0.84]     | **0.82 [0.73, 0.89]** | 0.82 [0.73, 0.88]     | 0.80 [0.69, 0.86]     |
| B Scattered trees    | 0.78 [0.69, 0.85] | 0.82 [0.71, 0.90]     | 0.80 [0.69, 0.89]     | 0.82 [0.71, 0.91]     | **0.83 [0.71, 0.92]** | 0.81 [0.69, 0.90]     |
| D Low plants         | 0.38 [0.27, 0.49] | **0.75 [0.60, 0.84]** | 0.48 [0.29, 0.64]     | 0.72 [0.55, 0.85]     | 0.54 [0.35, 0.69]     | 0.53 [0.35, 0.67]     |
| E Bare rock or paved | 0.91 [0.86, 0.94] | 0.94 [0.91, 0.96]     | 0.93 [0.90, 0.96]     | 0.95 [0.92, 0.97]     | 0.95 [0.93, 0.97]     | **0.96 [0.93, 0.98]** |
| F Bare soil or sand  | 0.39 [0.26, 0.49] | 0.85 [0.71, 0.94]     | 0.65 [0.44, 0.79]     | **0.92 [0.81, 0.97]** | 0.68 [0.47, 0.84]     | 0.70 [0.51, 0.84]     |
| G Water              | 0.90 [0.79, 0.96] | 1.00 [0.99, 1.00]     | **1.00 [0.99, 1.00]** | 0.99 [0.99, 1.00]     | 0.98 [0.93, 1.00]     | 0.97 [0.91, 1.00]     |
