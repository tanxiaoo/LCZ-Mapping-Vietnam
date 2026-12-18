"""Final maps: PCA + RF fitted on all polygons (tuned with the same 5 spatial folds), whole AOI (PRISMA scene) predicted.
Pixels with any missing input stay nodata (0). PNG maps (600 dpi) in maps/, GeoTIFFs in extra/."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import src  # first: clears a conflicting PROJ/GDAL install from the environment
import numpy as np
import pandas as pd

from src.grid import load_aoi, load_grid, profile
from src.io import city_arg, read_raster, write_raster
from src.model import CONFIGS, fit_final, load_xy, pcs_kept, predict_map
from src.plots import lcz_map, lcz_panel, map_context

cfg, args = city_arg(("--configs", dict(nargs="*", type=int, default=list(CONFIGS))),
                     ("--plot-only", dict(action="store_true", help="redraw the PNGs from the saved GeoTIFFs, no model")))
P, g = cfg["paths"], load_grid(cfg)
aoi, ctx = load_aoi(cfg, g), map_context(cfg)
proc, ex, mp = P["processed"], P["results"] / "extra", P["results"] / "maps"

if args.plot_only:
    classes = np.unique(pd.read_parquet(proc / "ref_pixels.parquet").lcz)
    for k in args.configs:
        lcz = np.nan_to_num(read_raster(ex / f"lcz_config{k}.tif")[0][0]).astype("uint8")
        lcz_map(lcz, ctx, classes, k, mp / f"config{k}.png")

for k in [] if args.plot_only else args.configs:
    layers = CONFIGS[k]
    if not all((proc / f"ref_{l}.npy").exists() for l in layers):
        print(f"config {k}: skipped, layer(s) missing among {layers}")
        continue
    X, groups, cols, px = load_xy(cfg, layers)
    model, params = fit_final(X, px.lcz.values, px.fold.values, px.train.values, groups, cfg)
    pd.DataFrame([{**params, **pcs_kept(model)}]).to_csv(ex / f"params_final_config{k}.csv", index=False)
    idx = [[i for l2, i in cols if l2 == l] for l in layers]
    lcz = predict_map(model, [proc / f"{l}.tif" for l in layers], idx, g)
    write_raster(ex / f"lcz_config{k}.tif", lcz, profile(g), [f"LCZ config {k}"], dtype="uint8")
    lcz_map(lcz, ctx, np.unique(px.lcz), k, mp / f"config{k}.png")
    print(f"config {k}: {params}, {(lcz > 0)[aoi].mean():.1%} of the AOI mapped")

# Six-panel figure once all six maps exist
tifs = {k: ex / f"lcz_config{k}.tif" for k in CONFIGS}
if all(p.exists() for p in tifs.values()):
    maps = {k: np.nan_to_num(read_raster(p)[0][0]).astype("uint8") for k, p in tifs.items()}
    classes = np.unique(pd.read_parquet(proc / "ref_pixels.parquet").lcz)
    lcz_panel(maps, ctx, classes, mp / "configs_panel.png", ex / "Fig_configs_panel.tif")
else:
    print("panel: waiting for all six configs")
