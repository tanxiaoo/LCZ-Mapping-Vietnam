"""Common valid mask, 2 km blocks, 5 outer folds (+ check), 50-pixel training sample (saved once).
Outputs in data/processed/<city>/: ref_pixels.parquet (one row per valid reference pixel) and
ref_<layer>.npy (feature values of those pixels, same row order)."""
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import src  # first: clears a conflicting PROJ/GDAL install from the environment
import geopandas as gpd
import numpy as np
import pandas as pd

from src.grid import bounds, load_grid
from src.io import city_arg, read_raster, save_md
from src.model import LAYERS
from src.plots import fold_map, map_context
from src.reference import lcz_label
from src.sampling import block_ids, fold_check, make_folds, sample_pixels

cfg, args = city_arg(("--new-sample", dict(action="store_true", help="accept a training sample that differs from the saved one (e.g. after new polygons)")))
P, CV, g = cfg["paths"], cfg["cv"], load_grid(cfg)
proc, ex = P["processed"], P["results"] / "extra"

# 1. Common valid mask over the reference pixels: valid in every layer of every config
pid = read_raster(proc / "ref_pid.tif")[0][0]
pid = np.nan_to_num(pid).astype(int)
r, c = np.nonzero(pid)
present = [l for l in LAYERS if (proc / f"{l}.tif").exists()]
missing = [l for l in LAYERS if l not in present]
if missing:
    print(f"PROVISIONAL: layers missing {missing}; the mask uses only {present}. Rerun when all exist.")
vals, valid = {}, np.ones(len(r), bool)
for l in present:
    a = read_raster(proc / f"{l}.tif")[0][:, r, c].T              # pixels x bands
    vals[l] = a
    valid &= np.isfinite(a).all(1)
print(f"{len(r)} reference pixels, {(~valid).sum()} dropped (missing in some layer), {valid.sum()} kept")

# 2. Polygons -> 2 km blocks (by centroid, anchored at the grid lower-left) -> 5 folds
polys = gpd.read_file(proc / "polygons.gpkg")
cls_of = polys.set_index("pid").lcz                               # all polygons, also those removed below
px =pd.DataFrame({"row": r[valid], "col": c[valid], "pid": pid[r[valid], c[valid]]})
n_valid = px.pid.value_counts()
lost = polys[~polys.pid.isin(n_valid.index)]
polys = polys[polys.pid.isin(n_valid.index)].copy()
l0, b0, _, _ = bounds(g)
ctr = polys.geometry.centroid
polys["block"] = block_ids(ctr.x, ctr.y, CV["block_m"], l0, b0)
polys["pixels"] = polys.pid.map(n_valid).values
polys["fold"], info = make_folds(polys, CV["outer_folds"], CV["fold_search_seeds"], cfg["seed"])
ft = fold_check(info)
ft.index = [lcz_label(i) for i in ft.index]

# 3. Pixel table, 50-pixel sample per polygon
px = px.merge(polys[["pid", "lcz", "block", "fold", "source"]], on="pid")
order = np.lexsort((px.col, px.row))                              # fixed row order
px = px.iloc[order].reset_index(drop=True)
keep = np.flatnonzero(valid)[order]
px["train"] = False
px.loc[sample_pixels(px.pid.values, CV["px_per_polygon"], cfg["seed"]), "train"] = True
px.to_parquet(proc / "ref_pixels.parquet")
for l in present:
    np.save(proc / f"ref_{l}.npy", vals[l][np.flatnonzero(valid)][order].astype("float32"))
h = hashlib.sha256(px.loc[px.train, ["row", "col"]].values.tobytes()).hexdigest()[:16]
hf = proc / "sample_hash.txt"
if hf.exists() and hf.read_text() != h and not args.new_sample:      # the sample is saved once
    sys.exit(f"training sample differs from the saved one ({hf.read_text()} -> {h}): check the common valid mask, "
             "or rerun with --new-sample if the change is intended (e.g. new polygons)")
print("training sample: " + ("unchanged" if hf.exists() and hf.read_text() == h else "new") + f" (hash {h})")
hf.write_text(h)

# 4. Reports
lines = [f"# Folds and sample ({cfg['city']})", "",
         "PROVISIONAL (layers missing: " + ", ".join(missing) + ")" if missing else "All layers present.", "",
         f"- Reference pixels: {len(r)}; dropped by the common valid mask: {(~valid).sum()}; kept: {valid.sum()}",
         f"- Polygons without any valid pixel (removed): {len(lost)} {lost.pid.tolist() if len(lost) else ''}",
         f"- Blocks: {CV['block_m']} m, {info['blocks']} non-empty; folds: {CV['outer_folds']}",
         f"- Tie-break seeds with every class in every fold: {info['seeds_all_classes']}; "
         f"class-share MAD {info['class_share_mad']:.3f}; fold pixel CV {info['fold_pixel_cv']:.3f}",
         f"- Training sample: {px.train.sum()} pixels (≤ {CV['px_per_polygon']} per polygon), hash {h}", "",
         "Polygons per class and fold:", "", ft.to_markdown(), "",
         "Valid pixels per fold: " + ", ".join(str(n) for n in px.groupby("fold").size().values)]
(ex / "folds.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
cls = sorted(cls_of.unique())
save_md(pd.DataFrame({"LCZ": [lcz_label(k) for k in cls],
                      "valid pixels": px.groupby("lcz").size().reindex(cls).fillna(0).astype(int).values,
                      "dropped pixels": pd.Series(pid[r[~valid], c[~valid]]).map(cls_of)
                      .value_counts().reindex(cls).fillna(0).astype(int).values}),
        ex / "dropped_pixels.md", title="Pixels kept and dropped by the common valid mask")
print("\n".join(lines))

# 5. Block / fold map
blk = polys.groupby("block").fold.first().reset_index()
ij = blk.block.str.split("_", expand=True).astype(int)
fold_map(pd.DataFrame({"x0": l0 + ij[0] * CV["block_m"], "y0": b0 + ij[1] * CV["block_m"],
                       "size": CV["block_m"], "fold": blk.fold}), map_context(cfg), ex / "fold_map.png")
