"""One-off figure (paper): the six HCMC bare-soil (F) reference polygons that changed clearly between the S2 single
date (2025-01-31, still green) and the PRISMA / labelling date (2025-03-19, bare); see a8_hcmc_label_date_ndvi.py.
True colour on the 30 m grid: S2 B4/B3/B2 (s2_single.tif); PRISMA mean of the bands inside S2 B4 (650-680 nm),
B3 (543-578 nm) and B2 (458-523 nm) (prisma.tif).
Stretch: per row (sensor) and band, linear over the pixels of the six chips together, so the chips of one row are
comparable: Sentinel-2 2-85 % (bright roofs saturate, so the green fields are visible), PRISMA 2-98 %. Polygon outline in yellow; NDVI (above each image) = polygon mean,
rounded from the exact value (not from the 3-decimal a8 table). Columns, left to right = pid 37, 87, 122, 142,
143, 145 (no title, pid or panel letters in the figure).
Size: 174 mm wide, Arial 8 pt, 600 dpi.
Output: results/figures/hcmc_green_f_polygons.png
Usage: python analysis/a11_hcmc_green_f_figure.py"""
import geopandas as gpd
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
import numpy as np
import rasterio

import _common as C
from src.io import load_cfg

GREEN = [37, 87, 122, 142, 143, 145]
OUT = C.ROOT / "results" / "figures" / "hcmc_green_f_polygons.png"
MM = 1 / 25.4
S2_HI, PR_HI = 85, 98                                   # upper stretch percentile per row
plt.rcParams.update({"font.family": "Arial", "font.size": 8})

cfg = load_cfg("hcmc")
proc = cfg["paths"]["processed"]
pol = gpd.read_file(proc / "polygons.gpkg").set_index("pid")
with rasterio.open(proc / "ref_pid.tif") as s:
    pid = s.read(1)
with rasterio.open(proc / "s2_single.tif") as s:
    b = dict(zip(s.descriptions, s.read()))
    tr = s.transform
    s2 = np.stack([b["B4"], b["B3"], b["B2"]])
    nd_s2 = (b["B8A"] - b["B4"]) / (b["B8A"] + b["B4"])
with rasterio.open(proc / "prisma.tif") as s:
    wl = np.array([float(d.split("_")[1]) for d in s.descriptions])
    band = lambda lo, hi: np.mean([s.read(int(i) + 1) for i in np.where((wl >= lo) & (wl <= hi))[0]], axis=0)
    pr = np.stack([band(650, 680), band(543, 578), band(458, 523)])
    nir = band(855, 875)
    nd_pr = (nir - pr[0]) / (nir + pr[0])

# chips: one size for all, largest polygon extent + 10 px margin on each side
inv = ~tr
ext = max(max(g.bounds[2] - g.bounds[0], g.bounds[3] - g.bounds[1]) for g in pol.loc[GREEN].geometry)
size = int(np.ceil(ext / tr.a)) + 20
origin = {}
for p in GREEN:
    cx, cy = inv * (pol.loc[p].geometry.centroid.x, pol.loc[p].geometry.centroid.y)
    origin[p] = (int(cy) - size // 2, int(cx) - size // 2)
chip = lambda a, p: a[..., origin[p][0]:origin[p][0] + size, origin[p][1]:origin[p][1] + size]


def stretch(img, hi_pct):
    """Linear 2 % - hi_pct % per band over the six chips together, to 0-1."""
    chips = np.stack([chip(img, p) for p in GREEN])          # (6, 3, size, size)
    lo, hi = np.nanpercentile(chips, [2, hi_pct], axis=(0, 2, 3))
    return np.clip((chips - lo[None, :, None, None]) / (hi - lo)[None, :, None, None], 0, 1)


rows = [("Sentinel-2\n2025-01-31", stretch(s2, S2_HI), nd_s2), ("PRISMA\n2025-03-19", stretch(pr, PR_HI), nd_pr)]
halo = [pe.withStroke(linewidth=1.0, foreground="black")]
fig, ax = plt.subplots(2, 6, figsize=(174 * MM, 64 * MM), gridspec_kw=dict(wspace=0.04, hspace=0.14,
                       left=0.075, right=0.995, top=0.94, bottom=0.01))
for i, (label, rgb, nd) in enumerate(rows):
    for j, p in enumerate(GREEN):
        a = ax[i, j]
        a.imshow(np.moveaxis(np.nan_to_num(rgb[j], nan=1.0), 0, -1), interpolation="nearest")
        g = pol.loc[p].geometry
        for ring in (g.geoms if g.geom_type == "MultiPolygon" else [g]):
            xy = np.array([inv * pt for pt in ring.exterior.coords]) - [origin[p][1] + 0.5, origin[p][0] + 0.5]
            a.plot(xy[:, 0], xy[:, 1], color="yellow", lw=0.9)
        a.set_title(f"NDVI {np.nanmean(nd[pid == p]):.2f}", fontsize=8, pad=2)
        a.set_xticks([]), a.set_yticks([])
    ax[i, 0].set_ylabel(label, fontsize=8)
a = ax[1, 0]                                                   # scale bar (all chips have the same scale)
a.plot([2, 2 + 300 / tr.a], [size - 3] * 2, color="white", lw=2, path_effects=halo)
a.text(2 + 150 / tr.a, size - 4.5, "300 m", color="white", ha="center", va="bottom", fontsize=8, path_effects=halo)
fig.savefig(OUT, dpi=600)
print(OUT, f"chip {size} px = {size * tr.a / 1000:.2f} km")
