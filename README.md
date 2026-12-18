# Local Climate Zone mapping in Hanoi and Ho Chi Minh City

Code and result tables for a study that maps Local Climate Zones (LCZs) at 30 m in two cloudy tropical cities,
Hanoi and Ho Chi Minh City (HCMC), Vietnam. It asks whether freely available data can replace hyperspectral imagery:
six input configurations, from urban canopy parameters alone to Sentinel-2, PRISMA and two geospatial embedding
products, are classified with the same random forest and assessed on the same reference data.

| Config | Predictors |
|---|---|
| 0 | Urban canopy parameters (UCPs): building height, building and impervious surface fraction, tree canopy height, sky view factor |
| 1 | Sentinel-2 single date (9 bands) + Sentinel-1 (VV, VH) + UCPs |
| 2 | Sentinel-2 2025 composite (median and IQR) + Sentinel-1 + UCPs |
| 3 | PRISMA (PCA of 187 bands per spectral region) + Sentinel-1 + UCPs |
| 4 | AlphaEarth 2025 embeddings (64 dimensions) + UCPs |
| 5 | TESSERA 2025 embeddings (128 dimensions) + UCPs |

Within a city, every configuration uses the same 30 m grid, reference pixels and spatial folds, so differences in
accuracy come from the inputs only.

## Results

All result tables are in [`tables/`](tables/README.md), as CSV (exact values) and Markdown (rounded as in the paper),
indexed with the manuscript section that cites each one:

- **Input data**: Sentinel-2 screening around the PRISMA dates, valid Sentinel-2 observations per pixel and per month,
  Sentinel-1 acquisitions, PRISMA bands and principal components, coverage of every layer.
- **Reference data**: polygons and pixels per class, distances between spatial folds, NDVI check of the HCMC polygons.
- **Accuracy**: overall accuracy and macro-F1, pairwise differences, per-class F1, precision and recall, confusion
  matrices and drop-factor analysis, for both cities and both weightings (pixel-based and polygon-balanced).

## Method in brief

- **Grid and area of interest.** The 30 m grid (EPSG:32648) is that of the co-registered PRISMA scene; the area of
  interest is the scene without a 90 m edge strip (907 km² in Hanoi, 920 km² in HCMC).
- **Reference data.** 268 polygons in 10 LCZ classes (Hanoi) and 207 in 14 classes (HCMC), labelled for the PRISMA
  acquisition date. Pixels without data in any predictor are removed once, so all configurations share the same pixels.
- **Classification.** Random forest, 500 trees, balanced class weights. Two parameters are tuned by macro-F1 in a
  nested spatial cross-validation: 2 km blocks grouped into 5 outer folds, with 4 inner folds. For Config 3, the PCA
  is refitted inside every fold.
- **Accuracy.** Pooled out-of-fold predictions; pixel-based and polygon-balanced metrics; 95% confidence intervals
  from a 1,000-replicate spatial block bootstrap, paired between configurations. A drop-factor analysis removes one
  input group at a time from Config 3.
- **Reproducibility.** Seed 42 everywhere; every path, date and setting is in `config/<city>.yaml`.

## Repository layout

```
config/<city>.yaml   paths, dates and settings of each city
gee/export.py        Google Earth Engine inputs (Sentinel-2, Sentinel-1, AlphaEarth), 10 m, on the grid
src/                 library: grid, aggregation, PRISMA, co-registration (GeFolki), Sentinel-1, reference data,
                     sampling, model, metrics, plots
scripts/             mapping pipeline, steps 01–12 (run per city with --city hanoi|hcmc; 12 covers both)
analysis/            one-off analyses behind numbers and figures of the paper (both cities per run)
reference/           reference polygons: original/ and added/ (with a README on how they were drawn)
tables/              result tables of the paper (CSV + Markdown) and their index
data/, results/      inputs, processed layers, maps and intermediate outputs (not in git)
```

## Installation

```
conda env create -f environment.yml
conda activate lcz-vietnam
earthengine authenticate          # for gee/export.py and the Earth Engine analyses
```

TESSERA is downloaded in a separate environment (zarr 3 needs numpy 2); see the comment at the end of
`environment.yml`. The Earth Engine project is set in `gee/export.py` and `analysis/_common.py`.

## Running the pipeline

Inputs that are not on Earth Engine (PRISMA scenes, reference polygons, building and canopy height, WorldCover, sky
view factor) are placed under `data/raw/<city>/` and `reference/` as listed in `config/<city>.yaml`.

| Step | Command | Output |
|---|---|---|
| 1 | `python scripts/01_grid.py --city hanoi` | grid and area of interest |
| – | `python scripts/00_map_layers.py --city hanoi` | city boundary and basemap for the maps |
| – | `python gee/export.py --city hanoi` | Sentinel-2, Sentinel-1 and AlphaEarth layers |
| – | `python scripts/00_coreg_prisma.py --city hcmc` | HCMC PRISMA co-registered to the Sentinel-2 single date |
| – | `python scripts/00_tessera.py --city hanoi` (TESSERA environment) | TESSERA embeddings on the grid |
| 2 | `python scripts/02_prisma_bands.py --city hanoi` | PRISMA band order check, removed bands, spectral regions |
| 3 | `python scripts/03_layers.py --city hanoi` | every predictor layer on the 30 m grid |
| 4 | `python scripts/04_data_checks.py --city hanoi` | coverage per layer and configuration |
| 5 | `python scripts/05_reference.py --city hanoi` | rasterised reference polygons |
| 6 | `python scripts/06_folds.py --city hanoi` | common valid mask, spatial folds, training sample |
| 7 | `python scripts/07_run_configs.py --city hanoi` | nested cross-validation of the six configurations |
| 8 | `python scripts/08_drop_factor.py --city hanoi` | drop-factor analysis on Config 3 |
| 10 | `python scripts/10_report.py --city hanoi` | accuracy, confusion (pixel and polygon-balanced) and parameter tables |
| 11 | `python scripts/11_compare_configs.py --city hanoi` | paired differences between configurations |
| 9 | `python scripts/09_final_maps.py --city hanoi` | final LCZ maps (PNG, GeoTIFF); `--plot-only` redraws them |
| 12 | `python scripts/12_tables.py` | result tables in `tables/` |

Run steps 1–11 for each city in the order of the table, then the analyses below, then step 12.
`06_folds.py` stops if the training sample would change; pass `--new-sample` after adding polygons.

## One-off analyses

Run once after the pipeline steps they read (each covers both cities); outputs go to `results/analysis/<topic>/`.

| Script | Content |
|---|---|
| `a1_s2_composite.py` | valid Sentinel-2 observations and months per pixel, acquisitions per month (figure of the paper) |
| `a2_s2_single_date_screening.py` | cloud, shadow and coverage of every Sentinel-2 image within ±60 days of PRISMA |
| `a3_s1_acquisitions.py` | Sentinel-1 acquisitions per month, duplicates, gaps |
| `a4_prisma_s2_shift.py` | remaining PRISMA–Sentinel-2 shift after co-registration |
| `a5_fold_distance.py` | distance to the nearest same-class polygon in another fold |
| `a6_reference_per_class.py` | polygons and pixels per class and fold |
| `a8_hcmc_label_date_ndvi.py` | NDVI of the HCMC polygons, Sentinel-2 date vs PRISMA date |
| `a9_hanoi_class_gain.py` | Hanoi per-class F1, PRISMA vs Sentinel-2 single date |
| `a10_hcmc_df_confusion.py` | HCMC low plants / bare soil confusion |
| `a11_hcmc_green_f_figure.py` | figure of the six HCMC bare-soil polygons that changed between the two dates |
| `a12_s2_valid_per_month.py` | share of the area with a valid Sentinel-2 observation in each month |

## Technical notes

**PRISMA band order.** The 239-band co-registered cube is not in ascending wavelength order: each detector cube of the
L2D product is stored reversed (bands 1–63 VNIR 407–977 nm, 64–68 empty, 69–239 SWIR 943–2497 nm). Band removal and
the PCA regions are therefore applied by wavelength: the 5 empty bands and the 1350–1459, 1804–2045 and 2449–2497 nm
ranges are removed (187 bands kept); regions VIS 400–700, NIR 700–1000, SWIR1 1000–1800 and SWIR2 2045–2445 nm.

**Edge strip.** The outermost PRISMA pixels are artificially dark (partly already in the L2D product, widened by
co-registration), so 3 pixels (90 m) are cut from every edge of the scene.

**Zero reflectance.** Some pixels, almost all water, have reflectance exactly 0 in a few low-signal or absorption
bands; the zeros are already in the L2D product. They are kept as valid values; only pixels with every band at 0
(outside the scene) are nodata. Reference pixels affected:
- Hanoi: 6,690 of 7,350 LCZ G pixels, 20 zero bands on average.
- HCMC: 2,921 of 6,493 LCZ G pixels, 0.9 zero bands on average.

**HCMC co-registration.** The HCMC PRISMA cube is co-registered again to the Sentinel-2 single date of Config 1
(2025-01-31) with GeFolki (red band, 30 m); the grid and area of interest are kept from the earlier cube.

**Aggregation to 30 m.**

| Layer | Source | Rule |
|---|---|---|
| Sentinel-2 single date, median, IQR | 10 m | area-weighted mean of valid reflectance |
| Sentinel-1 VV, VH | 10 m, annual median in linear power | mean in linear units, then dB |
| AlphaEarth | 10 m | area-weighted mean, renormalised to unit length |
| TESSERA v1.1 | 10 m | dequantised, then mean of the valid 10 m pixels |
| Building height, building surface fraction | GlobalBuildingAtlas, 3 m | mean over building pixels; share of building pixels |
| Impervious surface fraction | ESA WorldCover v200, 10 m | share of built-up pixels |
| Tree canopy height | ETH Global Canopy Height, 10 m | mean over canopy pixels |
| Sky view factor | 20 m (AW3D30 and GBA) | area-weighted mean |

Missing data are never filled: a 30 m cell is empty only if all its source pixels are missing.

## Data sources

- PRISMA Level-2D, © Italian Space Agency (ASI): 2025-11-13 (Hanoi), 2025-03-19 (HCMC)
- Sentinel-2 L2A (harmonized) with Cloud Score+ (Pasquarella et al. 2023); Sentinel-1 GRD; Copernicus, via Google Earth Engine
- AlphaEarth Foundations / Google Satellite Embedding V1 (Brown et al. 2025)
- TESSERA v1.1, 2025 (Feng et al. 2025), public Zarr store `https://data.source.coop/tessera/tessera/zarr/v1.1-dclimate/`
- GlobalBuildingAtlas (Zhu et al. 2025); ETH Global Canopy Height 2020 (Lang et al. 2023); ESA WorldCover v200
  (Zanaga et al. 2022); ALOS AW3D30 v3.2 (JAXA)
- Basemap and city boundaries: © OpenStreetMap contributors, ODbL

Third-party data are not redistributed here and remain under their own licences.

## License

The code in this repository is released under the [MIT License](LICENSE).
