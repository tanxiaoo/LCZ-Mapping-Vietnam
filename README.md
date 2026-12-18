# LCZ mapping in Hanoi and Ho Chi Minh City

Local Climate Zone maps from free multi-source data compared with hyperspectral PRISMA, for two cloudy
tropical cities. The study design is in [doc/plan.md](doc/plan.md). Six input configurations per city share one
30 m grid, the same reference pixels and the same spatial folds:

| Config | Inputs |
|---|---|
| 0 | UCPs only |
| 1 | S2 single date + S1 + UCPs |
| 2 | S2 2025 median + IQR + S1 + UCPs |
| 3 | PRISMA + S1 + UCPs |
| 4 | AlphaEarth 2025 + UCPs |
| 5 | TESSERA 2025 + UCPs |

Random Forest (500 trees, balanced class weights), nested spatial CV (2 km blocks, 5 outer / 4 inner folds),
95% CIs from a 1000-replicate block bootstrap, and a drop-factor test on Config 3. Seed 42 everywhere.

## Layout

```
config/<city>.yaml   every path, date and setting (each script reads only its city's file)
gee/export.py        Earth Engine inputs downloaded straight to data/raw/<city>/gee (no Drive), 10 m
src/                 functions: io, grid, aggregate, prisma, coreg, s1, reference, sampling, model, metrics, plots;
                     src/gefolki/ = GeFolki optical flow (copied from the original co-registration code)
scripts/             main mapping pipeline: the steps below, each run with --city hanoi|hcmc; rerun to update the maps
analysis/            one-off analyses for the paper (both cities per run); see "One-off analyses"
reference/original/  the 261 (Hanoi) and 195 (HCMC) polygons, unchanged
reference/added/     new polygons + README (who, when, basemap, rules)
data/                not in git: raw/<city>/ (inputs), processed/<city>/ (grid layers)
results/<city>/      main pipeline: maps/ (PNG, 600 dpi), tables/ (md), extra/ (csv, GeoTIFF, figures)
results/analysis/    one-off analyses, one folder per topic
results/figures/     figures drawn by hand for the paper (workflow, study area)
tables/              the paper's result tables (csv + md), grouped by topic, with an index: tables/README.md (in git)
```

## Order of steps

| Step | Command | Output |
|---|---|---|
| fetch | `.\scripts\00_fetch.ps1 -City hanoi` (PowerShell) | inputs from Research/ into data/raw, reference/original; co-registration code into `data/raw/<city>/coreg_src/` |
| 1 | `python scripts/01_grid.py --city hanoi` | `grid.json`, `aoi.json` (`grid_extent`: export rectangle for GEE; `aoi_corners`: 4 AOI corners in UTM and lon/lat), `aoi.gpkg` (AOI = PRISMA scene of `grid_tif` minus a 3 px border) |
| map layers | `python scripts/00_map_layers.py --city hanoi` (once) | city outline and OSM basemap in `data/raw/<city>/{boundary,basemap}/` |
| GEE | `python gee/export.py --city hanoi` (authenticated `earthengine-api`, project ee-xiaoo-503606) | `data/raw/<city>/gee/<city>_{s2_single,s2_composite,s1,alphaearth}.tif`; HCMC also `--layers s2_coreg_ref` (S2 red of the single date, for the co-registration) |
| coreg (HCMC) | `python scripts/00_coreg_prisma.py --city hcmc` (after GEE `s2_coreg_ref`; `--validate` reruns the old reference and compares) | `data/raw/hcmc/prisma/PR_20250319_30m_coreg20250131.tif` (+ `_flow.tif`, `_log.json`) |
| TESSERA | `.venv-tessera\Scripts\python scripts/00_tessera.py --city hanoi` | `data/raw/<city>/tessera/tessera_30m.tif` |
| 2 | `python scripts/02_prisma_bands.py --city hanoi` | TIF vs .he5 band check, SNR figure, removed bands, regions |
| 3 | `python scripts/03_layers.py --city hanoi` | `data/processed/<city>/<layer>.tif`, all on the grid |
| 4 | `python scripts/04_data_checks.py --city hanoi` | `coverage.md` (valid coverage per layer and config, temporal consistency) |
| 5 | `python scripts/05_reference.py --city hanoi` | polygon raster, `reference_polygons.md`, cloud check |
| 6 | `python scripts/06_folds.py --city hanoi [--new-sample]` | common valid mask, folds, 50-pixel sample (saved once: stops if the sample would change, unless `--new-sample`, e.g. after new polygons) |
| 7 | `python scripts/07_run_configs.py --city hanoi` | out-of-fold predictions, accuracy, parameters, PCs |
| 8 | `python scripts/08_drop_factor.py --city hanoi` | `drop_factor.csv` |
| 9 | `python scripts/09_final_maps.py --city hanoi` | `maps/config0..5.png`, `configs_panel.png`; GeoTIFFs in extra/ |
| 10 | `python scripts/10_report.py --city hanoi` | accuracy, drop-factor, confusion (pixel counts, and polygon-balanced from the out-of-fold predictions: `confusion_polygon_config<k>.csv`), parameter tables |
| 11 | `python scripts/11_compare_configs.py --city hanoi` | `config_diff_*.md`: paired difference of every pair of configs with 95% CI |
| 12 | `python scripts/12_tables.py [--check]` (both cities, after 09 and the analyses a1–a12) | `tables/`: every table of the paper as csv + md, indexed in `tables/README.md`; `--check` writes `tables/CHECK.md` (tables vs `report/Results_Summary` and the manuscript) |

Steps 3 and 6 skip, or mark as PROVISIONAL, any layer whose raw input is not there yet. Rerun 3–11 once every
input exists. When new polygons are added, rerun 4–11 with `06_folds.py --new-sample` (the folds are rebuilt and
checked again). `02_prisma_bands.py` stops if a new PRISMA cube changes the band order, kept bands or regions
(`--new-bands` to accept). Run order: 01–08, 10, 11, 09, then the analyses, then 12.

## One-off analyses

The scripts in `analysis/` produce numbers and figures used to write the paper. Unlike the main pipeline, they are
run once (each covers both cities), after the pipeline steps they read; rerun one only if its inputs change. Outputs
go to `results/analysis/<topic>/`. The GEE ones need the authenticated `earthengine-api`.

| Script | Reads | Output (`results/analysis/…`) |
|---|---|---|
| `a1_s2_composite.py [--refresh]` | `s2_comp_qa.tif` (step 3), GEE (cached in the csv) | `s2_composite/`: `Fig_s2_composite_qa.png` (+ .tif, both cities), `<city>_valid_panel.png`, `s2_composite_stats.md` (valid observations and months per pixel), `<city>_s2_acquisitions.csv` and `s2_acquisitions_per_month.md` (AOI share covered and valid per acquisition, per month; duplicate S2 products) |
| `a2_s2_single_date_screening.py` | GEE, `aoi.gpkg` | `s2_single_date_screening/`: `<city>.csv`, `screening.md` (every S2 date within ±60 days of PRISMA: AOI covered, cloud, shadow, usable) |
| `a3_s1_acquisitions.py` | GEE, `aoi.gpkg` | `s1_acquisitions/`: `<city>_products.csv` (duplicate flag), `s1_per_month.md` (acquisitions per month, gaps, duplicates, observations per pixel) |
| `a4_prisma_s2_shift.py` | `prisma.tif`, `s2_single.tif` (step 3) | `prisma_s2_shift/`: `shift.md`, `<city>_windows.csv` (remaining PRISMA–S2 shift, phase correlation) |
| `a5_fold_distance.py` | `polygons.gpkg`, `ref_pixels.parquet` (step 6) | `fold_distance/`: `fold_distance.md`, `<city>_polygons.csv` (distance to the nearest same-class polygon in another fold) |
| `a6_reference_per_class.py` | `ref_pixels.parquet` (step 6) | `reference_per_class/`: `<city>.csv`, `reference_per_class.md` (polygons, valid and training pixels per class, polygons per fold) |
| `a8_hcmc_label_date_ndvi.py` | `polygons.gpkg`, `ref_pid.tif`, `s2_single.tif`, `prisma.tif`; GEE (S2 2025-01-31, 2025-02-28) | `hcmc_label_date_ndvi/`: `ndvi.md`, `polygons.csv` (NDVI of all HCMC reference polygons, S2 single date vs PRISMA date; changed clearly = adjusted difference > 0.20) |
| `a9_hanoi_class_gain.py` | `oof_config1/3.parquet` (step 7), `drop_factor.csv` (step 8) | `hanoi_class_gain/`: `class_gain.md`, `prisma_minus_s2.csv`, `drop_per_class.csv` (per-class F1, PRISMA − S2 single date and drop-factor, paired CIs) |
| `a10_hcmc_df_confusion.py` | `oof_config1/3.parquet` (step 7); the six green F polygons from a8 | `hcmc_df_confusion/`: `df_confusion.md`, `per_polygon.csv` (HCMC D and F omission/commission, S2 single date vs PRISMA, with and without the six polygons) |
| `a12_s2_valid_per_month.py [--refresh]` | GEE, `aoi.gpkg` (cached in the csv) | `s2_valid_per_month/`: `<city>.csv`, `valid_per_month.md` (AOI share with at least one valid S2 observation, Cloud Score+ ≥ 0.60, in each month of 2025; the yearly sum / 100 equals the mean valid months per pixel of a1) |
| `a11_hcmc_green_f_figure.py` | `s2_single.tif`, `prisma.tif`, `polygons.gpkg`; NDVI from a8 | `results/figures/hcmc_green_f_polygons.png` (the six F polygons green on 2025-01-31, true colour S2 vs PRISMA) |

`scripts/12_tables.py` collects these and the pipeline outputs into `tables/` (the tables a reader of the paper finds in
the repository). `report/Results_Summary/make_tables.py` and `make_s2_cloud_tables.py` still turn the same outputs into
the LaTeX tables of the report.

## Fetching data from Research/ (do not fill C:)

`Research/` is a junction to a **shared OneDrive folder** owned by another account. It is read-only for this
project: never edit, move or delete anything in it. Its files are cloud-only placeholders. Reading one downloads it
to C:, and C: has little free space.

- Use **`scripts/00_fetch.ps1`** only. For each file listed under `fetch:` in `config/<city>.yaml`, one at a time, it:
  1. copies the file into the repo
  2. checks the size
  3. frees the C: copy (`attrib +U -P`, the same as Explorer's "Free up space")
  4. moves on to the next file

  At the end it checks that no listed file is still stored on C:. It skips files already in the repo.
  `-Only <text>` fetches a subset.
- **Never use Git Bash** (`find`, `ls`, `du`, `grep -r`, `cp`, …) on `Research/`. It opens, and so downloads, every
  file it touches (once 18.9 GB). Use PowerShell `Get-ChildItem -LiteralPath` to list a folder; it reads metadata only.
- OneDrive must be running.

Files per city (paths relative to Research/):

| Input | Hanoi | HCMC |
|---|---|---|
| PRISMA, co-registered, 30 m (the grid and AOI, `grid_tif`) | `PRISMA_S2_Processing_Hanoi/PRISMA_outputs/coregistered/PR_20251113_30m.tif` (also the features) | `PRISMA_S2_Processing_HCMC/…/PR_20250319_30m.tif` (grid and AOI only; features co-registered again, see below) |
| Polygons | `Project_Outputs/data_paper_RemoteSensing/Hanoi/training_samples/{training,testing}_set_20251113.gpkg` | `…/HCMC/training_samples/{training,testing}_set_20250319.gpkg` |
| Building height, GBA 3 m | `LCZ_UCP_Data/Hanoi/Raw_UCPs/Building_Height_GBA/Building_Heights_3m_AV.tif` | `LCZ_UCP_Data/HCMC/Raw_UCPs/Building_Height_GBA/gba_bh_3m.tif` |
| Canopy height, ETH 10 m | `LCZ_UCP_Data/Hanoi/Raw_UCPs/Canopy_Height_Hanoi/Canopy_Height_10m_Hanoi.tif` | `LCZ_UCP_Data/HCMC/Raw_UCPs/Canopy Height/Canopy_Height_10m_HCMC.tif` |
| WorldCover v200 (2021), 10 m | `LCZ_UCP_Data/Hanoi/Raw_UCPs/ESA_Land_Cover_2021/ESA_WorldCover_10m.tif` | `LCZ_UCP_Data/HCMC/Raw_UCPs/ESA_Land_cover_2021/ESA_WorldCover_10m (1).tif` |
| SVF, 20 m (finest available) | `PRISMA_S2_Processing_Hanoi/layers/UCPs_S/20m/Sky_View_Factor_20m_S.tif` | `PRISMA_S2_Processing_HCMC/layers/UCPs_S/20m/Sky_View_Factor_20m_S.tif` |

The PRISMA L2D `.he5` files (only for the band check) are in `data/raw/<city>/prisma/`.

**HCMC cloudy water polygons** (`05_reference.py`, cloud check): the clouds are in the S2 single date (2025-01-31) only,
in training_set_20250319 fid 78 and testing_set_20250319 fid 140; Cloud Score+ masks them. PRISMA is clear over
every water polygon, so no PRISMA brightness threshold is used. The common valid mask removes the masked pixels.

## The 30 m grid

The grid is taken from the **co-registered PRISMA TIF** `PR_<date>_30m.tif`: EPSG:32648, 30 m, its origin
and extent. Hanoi is 1218 × 1192 px with origin (567120, 2340000); HCMC is 1223 × 1184 px with origin (663120, 1211000).
PRISMA itself is not resampled. Every other layer is reprojected onto this grid, and missing data stay NaN, never 0.

**HCMC PRISMA co-registration** (`00_coreg_prisma.py`, `src/coreg.py`). The Research cube `PR_20250319_30m.tif` was
co-registered to a 2024-04-16 S2 image. Here the L2D cube is co-registered again to the S2 single date of the configs
(2025-01-31, B4 L2A, no cloud mask, tiles mosaicked), with the code of the original notebook: GeFolki `EFolki`
(iteration 4, radius 100, rank 4, levels 5) on the 665 nm band against S2 red (20 m → 30 m bilinear), then `wrapData`
on every band. The old cube stays `grid_tif` (grid and AOI), so the grid, AOI, folds and sample do not change; the new
cube `PR_20250319_30m_coreg20250131.tif` is `prisma_tif` (the features), with the same 239-band order. `--validate`
reruns the method with the old reference and reproduces the Research cube (max difference 6e-8). The remaining shift
against S2 is in `results/analysis/prisma_s2_shift/`.

**PRISMA band order** (`02_prisma_bands.py`, `results/<city>/extra/prisma_band_check.md`). The TIF has all 239
bands, but **not** in ascending wavelength order. Each detector cube of the L2D file is stored reversed: bands 1–63
are VNIR 407–977 nm, 64–66 are the 3 empty VNIR bands, 67–68 are the 2 empty SWIR bands, and 69–239 are SWIR
943–2497 nm. This was found by matching the TIF mean spectrum to the .he5 mean spectrum (r = 0.99998, Hanoi;
1.00000, HCMC). Band removal and PCA regions are therefore applied **by wavelength**. Removed: the 5 empty bands
plus 1349.79–1459.32, 1803.59–2044.68 and 2449.14–2497.12 nm, 52 bands in all, leaving 187. PCA regions: VIS
400–700 (36 bands), NIR 700–1000 including the 943–977 nm SWIR overlap (34), SWIR1 1000–1800 (65), and SWIR2
2045–2445 (52).

**AOI = the PRISMA scene without its 90 m border.** One PRISMA scene is about 30 × 30 km and tilted 11–12° from north, so it fills about 70%
of the rectangular grid. The outer 3 pixels are cut off (`aoi_trim_px`, `01_grid.py`), which leaves 906.9 of 917.5 km² in
Hanoi and 920.1 of 930.9 km² in HCMC. Every layer is set to nodata outside the AOI
(`03_layers.py`), so all statistics, reference pixels and maps of every config refer to this AOI. `aoi.gpkg` holds it
for QGIS (`prisma_footprint`), with the grid rectangle (`grid_extent`) and the area where every layer has data
(`valid_all_layers`, from step 4). New polygons must lie inside `prisma_footprint`.

Why the border is cut: the outermost PRISMA pixels are too dark (median VIS reflectance of the first pixels from the edge):

| Edge | L2D .he5 | Co-registered TIF | Inside the scene |
|---|---|---|---|
| Hanoi, top | 0.000, 0.021, 0.050 | 0.000, 0.005, 0.029 | 0.06 |
| HCMC, top | 0.077, 0.084, 0.086 | 0.034, 0.088, 0.099 | 0.10 |

The first pixel on every side is darker in the co-registered TIF than in the L2D product. The first two rows at the top
of the Hanoi scene are already dark in the L2D product, and co-registration widens them to three.

**PRISMA zero values.** Some pixels inside the scene have reflectance exactly 0 in a few bands: about 5% of the
footprint in Hanoi and 2% in HCMC. The zeros are already in the L2D product (DN = 0 with `L2ScaleMin` = 0, most
likely negative reflectance clipped to 0); co-registration did not create them. They are almost all water (S2 NDWI > 0
for 89% of these pixels in Hanoi, 94% in HCMC), mainly in the low-signal and absorption bands (943–960, 1120, 1339,
1470–1481 nm), where water is nearly black. Reference pixels affected:
- Hanoi: 6,690 of 7,350 LCZ G pixels, 20 zero bands on average.
- HCMC: 2,921 of 6,493 LCZ G pixels, 0.9 zero bands on average.
- Land classes: under 120 pixels per city.

The zeros are kept as valid values ("very dark"), not set to nodata; otherwise most Hanoi water pixels would leave
through the common valid mask. Only pixels with every band = 0 (outside the scene) are nodata.

## Aggregation to 30 m

| Layer | Source resolution | Rule |
|---|---|---|
| S2 single date, S2 median and IQR | 10 m export (20 m bands repeated) | area-weighted mean of valid reflectance |
| S2 valid count, valid months | 10 m | area mean; pixels with < 5 observations are **flagged, values kept**. One observation = one acquisition (the tiles of the same date and orbit are mosaicked first), so tile overlaps are not counted twice: Hanoi 172 tiles → 86 acquisitions, HCMC 346 → 171 |
| S1 VV, VH | 10 m, linear power (annual median of one image per acquisition: slices of a pass mosaicked, duplicate products of the same datatake and slice removed, `src/s1.py`; 27 acquisitions in Hanoi, 30 in HCMC, one duplicate removed in each) | mean in linear units, then 10·log10 → dB |
| AlphaEarth | 10 m | area-weighted mean per component, then renormalised to unit length |
| TESSERA v1.1 | 10 m, same origin as the grid | dequantised (int8 × per-pixel scale), then mean of the valid pixels of the 3 × 3 block in each cell |
| BH (GBA) | 3 m | mean over building pixels (> 0); 0 if the cell has none |
| BSF (GBA) | 3 m | area share of building pixels |
| ISF (WorldCover v200, code 50) | 10 m (EPSG:4326) | area share of built-up pixels; WorldCover 0 = no data |
| TCH (ETH) | 10 m | mean over canopy pixels (> 0); 0 if none; Hanoi 255 = no data |
| SVF | 20 m | area-weighted mean of valid values |

The GEE exports use a 10 m `crsTransform` snapped to the grid origin, so every 10 m pixel nests exactly in one
30 m cell. **GBA (3 m) and SVF (20 m) do not nest exactly** in the 30 m grid, and neither does WorldCover (in
EPSG:4326). They are aggregated with GDAL `Resampling.average`, which weights each source pixel by the area it
shares with the 30 m cell. For BH and TCH, the mean over positive pixels is mean(v) / mean(v > 0), both computed
this way.

## Figures

`src/plots.py` follows the Applied Geomatics rules: exact width of 84 mm (count and fold maps) or 174 mm (LCZ maps: legend on the right; six-panel figure:
3 rows x 2 columns, legend below, at most 234 mm high), Arial 8 pt in the 84 mm figures and 10.7 pt in the 174 mm ones (the manuscript text is 130.7 mm wide, so
`\includegraphics[width=\linewidth]` shrinks them to 75% and 10.7 pt prints as 8 pt), 600 dpi, lines of at least 0.3 pt, parts labelled a–f, no titles (configs are explained in the
caption). `configs_panel.png` is also saved as `extra/Fig_configs_panel.tif`, since the journal prefers TIFF for images.
LCZ colours are the official WUDAPT scheme (https://www.wudapt.org/?p=52427; `LCZ` in `src/reference.py`); fold colours are colour-blind safe. To redraw the LCZ maps from the saved GeoTIFFs
without training (about 30 s): `python scripts/09_final_maps.py --city hanoi --plot-only`. The basemap is OSM Standard and the
blue line is the city boundary. The small grey line "© OpenStreetMap contributors" on each map (six-panel figure: "Basemap: © …")
is the credit required by the OSM licence. The caption must say that the HCMC boundary is the one before the July 2025 merger.

## Data sources

- PRISMA L2D, ASI (2025-11-13 Hanoi, 2025-03-19 HCMC)
- Sentinel-2 SR harmonized with Cloud Score+ (Pasquarella et al. 2023)
- Sentinel-1 GRD
- AlphaEarth / Google Satellite Embedding V1 (Brown et al. 2025)
- TESSERA v1.1, 2025 (Feng et al. 2025), public Zarr store `https://data.source.coop/tessera/tessera/zarr/v1.1-dclimate/` (group `utm48`). The npy tile archive has no 2025 tiles over either city.
- Global Building Atlas
- ETH Global Canopy Height 2020 (Lang et al. 2023)
- ESA WorldCover v200 (Zanaga et al. 2022)
- ALOS AW3D30 (SVF)
- Basemap (OSM Standard, zoom 11) and city boundaries (relations 1903516 and 1973756, as of the PRISMA dates): © OpenStreetMap contributors, ODbL
