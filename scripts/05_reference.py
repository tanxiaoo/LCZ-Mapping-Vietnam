"""Reference polygons on the grid: original + added, cloud check (HCMC #44, #31), polygon table."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import src  # first: clears a conflicting PROJ/GDAL install from the environment
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio

from src.grid import load_aoi, load_grid, profile
from src.io import city_arg, read_raster, save_md, write_raster
from src.plots import save_png
from src.reference import lcz_label, load_polygons, polygon_table, rasterize_polygons

cfg = city_arg()
P, R, g = cfg["paths"], cfg["reference"], load_grid(cfg)
ex, tb = P["results"] / "extra", P["results"] / "tables"

polys = load_polygons(cfg)
n_orig = int((polys.source == "original").sum())
assert n_orig == R["n_original"], f"{n_orig} original polygons, expected {R['n_original']}"
print(f"{n_orig} original + {(polys.source == 'added').sum()} added polygons")

pid = rasterize_polygons(polys, g)
n_all = pd.Series(pid[pid > 0]).value_counts()
pid[~load_aoi(cfg, g)] = 0                                       # only pixels inside the AOI (PRISMA scene)
n_px = pd.Series(pid[pid > 0]).value_counts()
empty = polys.pid[~polys.pid.isin(n_px.index)].tolist()
if empty:
    print(f"warning: polygons without any pixel in the AOI: {empty}")

# Cloud check: every water polygon, cloud in PRISMA (bright VIS) and/or in S2 single date (CS+ masked).
# Clouds masked by CS+ are already NaN in s2_single and leave through the common valid mask (06).
# A PRISMA threshold (cloud_vis_threshold) is applied only to the polygons listed in cloud_polygons.
cloud = np.zeros_like(pid, bool)
rows, notes = [], []
if R.get("cloud_check"):
    with rasterio.open(P["processed"] / "prisma.tif") as s:
        vi = [i + 1 for i, n in enumerate(s.descriptions) if n.startswith("VIS")]
    vis = read_raster(P["processed"] / "prisma.tif", vi)[0].mean(0)       # mean VIS reflectance
    s2p = P["processed"] / "s2_single.tif"
    s2 = read_raster(s2p, [1])[0][0] if s2p.exists() else None
    thr, listed = R.get("cloud_vis_threshold"), set(R.get("cloud_polygons") or [])
    for p in polys[polys.lcz == 17].itertuples():
        m = pid == p.pid
        if not m.any():
            continue
        v = vis[m]
        key = f"{p.file}:{p.fid}"
        rows.append({"file:fid": key, "pid": p.pid, "pixels": int(m.sum()),
                     "PRISMA VIS p95": np.nanpercentile(v, 95), "PRISMA VIS > 0.10 (%)": 100 * np.mean(v > 0.10),
                     "S2 single CS+ masked (%)": np.nan if s2 is None else 100 * np.isnan(s2[m]).mean()})
        if thr is not None and key in listed:
            cloud |= m & (vis > thr)
    rows = pd.DataFrame(rows)
    show = rows[(rows["PRISMA VIS > 0.10 (%)"] > 0) | (rows["S2 single CS+ masked (%)"] > 0)].head(4)
    if len(show):                                                 # figure of the cloudy water polygons
        fig, axes = plt.subplots(2, len(show), figsize=(1.8 * len(show), 3.6), squeeze=False)
        for k, p in enumerate(show.itertuples()):
            m = pid == p.pid
            r, c = np.where(m)
            win = np.s_[max(r.min() - 10, 0):r.max() + 10, max(c.min() - 10, 0):c.max() + 10]
            axes[0, k].imshow(vis[win], cmap="gray", vmin=0, vmax=0.15)
            axes[1, k].imshow(np.isnan(s2[win]) if s2 is not None else vis[win] * 0, cmap="Reds", vmin=0, vmax=1)
            for a, col in ((axes[0, k], "red"), (axes[1, k], "blue")):
                a.contour(m[win], [0.5], colors=col, linewidths=0.6)
                a.set_xticks([]), a.set_yticks([])
            axes[0, k].set_title(f"{p._1}\nPRISMA VIS", fontsize=8)
            axes[1, k].set_title("S2 CS+ masked", fontsize=8)
        fig.tight_layout()
        save_png(fig, ex / "cloud_check.png")
    notes.append("PRISMA cloud threshold: " + ("none" if thr is None else
                                                f"VIS > {thr} in {sorted(listed)}, {int(cloud.sum())} pixels masked"))
write_raster(P["processed"] / "ref_pid.tif", np.where(cloud, 0, pid), profile(g), ["pid"], dtype="int32")
polys.rename(columns={"fid": "fid_in_file"})[["pid", "lcz", "source", "file", "fid_in_file", "geometry"]] \
    .to_file(P["processed"] / "polygons.gpkg")

# Tables: all polygons, and added polygons on their own
t = polygon_table(polys, n_px, n_px)
t = t[[c for c in t.columns if not c.startswith("valid")]]
lines = [f"# Reference polygons ({cfg['city']})", "", f"Original polygons: {n_orig} (checked).", "",
         t.to_markdown(index=False), ""]
added = polys[polys.source == "added"]
part = polys.assign(px_aoi=polys.pid.map(n_px).fillna(0).astype(int), px=polys.pid.map(n_all).fillna(0).astype(int))
part = part[part.px_aoi < part.px]
lines += ["Pixels are counted inside the AOI (PRISMA scene). Polygons partly or fully outside it:", "",
          part.assign(LCZ=part.lcz.map(lcz_label))[["pid", "file", "fid", "LCZ", "px", "px_aoi"]].to_markdown(index=False)
          if len(part) else "None.", ""]
lines += ["## Added polygons", "", added.assign(LCZ=added.lcz.map(lcz_label), pixels=added.pid.map(n_px).fillna(0).astype(int))
          [["pid", "file", "LCZ", "pixels"]].to_markdown(index=False) if len(added) else "None yet.", ""]
if len(rows):
    lines += ["## Cloud check: water polygons", "",
              rows.to_markdown(index=False, floatfmt=".3f"), ""] + notes
(tb / "reference_polygons.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
