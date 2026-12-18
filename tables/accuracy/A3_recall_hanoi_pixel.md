# A3. Hanoi: per-class recall (producer's accuracy), pixel-based

Pooled out-of-fold predictions of the nested spatial CV (5 folds, 2 km blocks); 95 % CI from a 1,000-replicate 2 km block bootstrap. Pixel-based: every test pixel counts once; polygon-balanced: each pixel weighted by 1 / valid pixels of its polygon. Configs: 0 = UCPs only; 1 = S2 single date + S1 + UCPs; 2 = S2 median + IQR + S1 + UCPs; 3 = PRISMA + S1 + UCPs; 4 = AlphaEarth + UCPs; 5 = TESSERA + UCPs. Bold = best per class.

Source: scripts/07_run_configs.py → results/<city>/extra/accuracy_config<k>.csv. Manuscript: 4.5; Sect. 5 (in revision).

Exact values: [A3_recall_hanoi_pixel.csv](A3_recall_hanoi_pixel.csv).

| LCZ                  | 0 UCPs only       | 1 S2 single date      | 2 S2 composite    | 3 PRISMA              | 4 AlphaEarth          | 5 TESSERA         |
|:---------------------|:------------------|:----------------------|:------------------|:----------------------|:----------------------|:------------------|
| 3 Compact low-rise   | 0.75 [0.68, 0.81] | 0.90 [0.86, 0.93]     | 0.91 [0.87, 0.94] | **0.95 [0.92, 0.97]** | 0.94 [0.91, 0.97]     | 0.93 [0.90, 0.96] |
| 4 Open high-rise     | 0.73 [0.59, 0.82] | 0.75 [0.67, 0.81]     | 0.74 [0.68, 0.81] | 0.76 [0.71, 0.82]     | **0.78 [0.68, 0.85]** | 0.75 [0.69, 0.81] |
| 5 Open mid-rise      | 0.53 [0.45, 0.63] | 0.69 [0.60, 0.78]     | 0.67 [0.57, 0.77] | **0.74 [0.63, 0.83]** | 0.66 [0.49, 0.81]     | 0.70 [0.54, 0.84] |
| 6 Open low-rise      | 0.63 [0.50, 0.76] | 0.77 [0.67, 0.84]     | 0.74 [0.62, 0.83] | 0.76 [0.66, 0.84]     | **0.80 [0.64, 0.89]** | 0.76 [0.65, 0.84] |
| 8 Large low-rise     | 0.56 [0.51, 0.62] | 0.80 [0.76, 0.85]     | 0.82 [0.79, 0.87] | **0.88 [0.84, 0.93]** | 0.78 [0.72, 0.85]     | 0.83 [0.77, 0.88] |
| B Scattered trees    | 0.82 [0.74, 0.89] | 0.81 [0.69, 0.92]     | 0.82 [0.69, 0.92] | **0.85 [0.71, 0.95]** | 0.81 [0.66, 0.94]     | 0.82 [0.69, 0.92] |
| D Low plants         | 0.36 [0.27, 0.49] | **0.74 [0.54, 0.89]** | 0.39 [0.23, 0.60] | 0.71 [0.49, 0.89]     | 0.50 [0.30, 0.73]     | 0.50 [0.33, 0.69] |
| E Bare rock or paved | 0.89 [0.82, 0.95] | 0.91 [0.85, 0.96]     | 0.88 [0.80, 0.95] | 0.92 [0.86, 0.96]     | **0.93 [0.88, 0.97]** | 0.91 [0.85, 0.96] |
| F Bare soil or sand  | 0.40 [0.32, 0.47] | 0.90 [0.82, 0.97]     | 0.76 [0.56, 0.90] | **0.93 [0.83, 0.99]** | 0.79 [0.58, 0.94]     | 0.81 [0.59, 0.96] |
| G Water              | 0.96 [0.92, 0.98] | **1.00 [1.00, 1.00]** | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00]     | 0.99 [0.98, 1.00]     | 0.99 [0.97, 1.00] |
