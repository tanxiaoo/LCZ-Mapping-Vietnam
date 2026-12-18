"""One-off analysis: did the HCMC reference polygons (all classes) change between the S2 single
date (2025-01-31, Config 1) and the PRISMA / labelling date (2025-03-19)?
NDVI per polygon, mean over its pixels:
  - S2 2025-01-31: data/processed/hcmc/s2_single.tif (30 m grid, Cloud Score+ masked), (B8A - B4) / (B8A + B4)
  - PRISMA 2025-03-19: data/processed/hcmc/prisma.tif, mean of the bands inside S2 B4 (650-680 nm) and B8A
    (855-875 nm), same formula
  - S2 2025-02-28 (orbit 118, the clearest image near PRISMA, covers ~77 % of the AOI) and, as a cross-check,
    2025-01-31: Earth Engine, 10 m, each tile Cloud Score+ masked (cs >= threshold) then mosaicked; a polygon
    is used for a date only if >= 90 % of it is valid
Pixels of a polygon = grid pixels whose centre is inside it (ref_pid.tif). PRISMA and S2 differ in sensor and
processing, so a change is judged against the median NDVI difference of all other reference polygons; changed clearly
= |adjusted difference| > CLEAR.
Outputs: results/analysis/hcmc_label_date_ndvi/{polygons.csv, ndvi.md}.
Usage: python analysis/a8_hcmc_label_date_ndvi.py"""
import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio

import _common as C
from src.io import load_cfg
from src.reference import LCZ

OUT = C.out_dir("hcmc_label_date_ndvi")
cfg = load_cfg("hcmc")
proc, thr = cfg["paths"]["processed"], cfg["s2"]["cs_threshold"]
CLEAR = 0.20                                                          # |adjusted difference| = changed clearly
MIN_VALID = 0.9

pol = gpd.read_file(proc / "polygons.gpkg")
with rasterio.open(proc / "ref_pid.tif") as s:
    pid = s.read(1)
with rasterio.open(proc / "s2_single.tif") as s:
    b = dict(zip(s.descriptions, s.read()))
    nd_s2 = (b["B8A"] - b["B4"]) / (b["B8A"] + b["B4"])
with rasterio.open(proc / "prisma.tif") as s:
    wl = np.array([float(d.split("_")[1]) for d in s.descriptions])
    red_i, nir_i = np.where((wl >= 650) & (wl <= 680))[0], np.where((wl >= 855) & (wl <= 875))[0]
    red = np.mean([s.read(int(i) + 1) for i in red_i], axis=0)
    nir = np.mean([s.read(int(i) + 1) for i in nir_i], axis=0)
    nd_pr = (nir - red) / (nir + red)
print(f"PRISMA bands: red {wl[red_i].round(1).tolist()}, NIR {wl[nir_i].round(1).tolist()}")


def per_polygon(nd):
    """Mean NDVI and valid share per pid (valid = not NaN)."""
    m = pid > 0
    df = pd.DataFrame({"pid": pid[m], "v": nd[m]})
    g = df.groupby("pid").v
    return pd.DataFrame({"mean": g.mean(), "valid": g.apply(lambda x: x.notna().mean())})


loc = {"s2_0131": per_polygon(nd_s2), "prisma_0319": per_polygon(nd_pr)}

# Earth Engine: 2025-01-31 (cross-check) and 2025-02-28, 10 m
ee = C.ee_init()
fc = ee.FeatureCollection([ee.Feature(ee.Geometry(g.__geo_interface__, cfg["crs"], False), {"pid": int(p)})
                           for p, g in zip(pol.pid, pol.geometry)])
raw0 = (ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
        .linkCollection(ee.ImageCollection("GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED"), ["cs"]))
gee = {}
for day, key in (("2025-01-31", "s2_0131_gee"), ("2025-02-28", "s2_0228_gee")):
    raw = raw0.filterBounds(fc.geometry()).filterDate(day, ee.Date(day).advance(1, "day"))
    print(day, raw.aggregate_array("system:index").getInfo())
    masked = raw.map(lambda im: im.updateMask(im.select("cs").gte(thr)))
    m = masked.mosaic()
    nd = m.normalizedDifference(["B8A", "B4"]).rename("ndvi")
    data = raw.mosaic().select("B4").mask().gt(0).unmask(0).rename("data")
    valid = m.select("B4").mask().gt(0).unmask(0).rename("valid")
    r = ee.Image.cat(nd, data, valid).reduceRegions(fc, ee.Reducer.mean(), 10, cfg["crs"]).getInfo()
    d = pd.DataFrame([f["properties"] for f in r["features"]]).set_index("pid")
    gee[key] = pd.DataFrame({"mean": d.get("ndvi"), "valid": d.valid})
src = {**loc, **gee}

t = pol[["pid", "lcz", "source"]].set_index("pid")
for k, v in src.items():
    t[f"{k}_ndvi"] = v["mean"]
    t[f"{k}_valid"] = v["valid"]
    t.loc[t[f"{k}_valid"] < MIN_VALID, f"{k}_ndvi"] = np.nan
t["d_prisma_s2"] = t.prisma_0319_ndvi - t.s2_0131_ndvi                 # PRISMA (03-19) minus S2 (01-31)
t["d_0228_0131"] = t.s2_0228_gee_ndvi - t.s2_0131_gee_ndvi            # S2 (02-28) minus S2 (01-31), same sensor
t["d_prisma_0228"] = t.prisma_0319_ndvi - t.s2_0228_gee_ndvi
DIFFS = ("d_prisma_s2", "d_0228_0131", "d_prisma_0228")
for c in DIFFS:                                                       # minus the median of all OTHER polygons
    v = t[c]
    t[f"{c}_offset"] = [v.drop(i).median() for i in t.index]
    t[f"{c}_adj"] = v - t[f"{c}_offset"]
t["changed"] = t.d_prisma_s2_adj.abs() > CLEAR
t.round(4).to_csv(OUT / "polygons.csv")

name = {k: f"{v[0]} {v[1]}" for k, v in LCZ.items()}
chk = t.dropna(subset=["d_prisma_s2_adj"])
spread = chk.d_prisma_s2_adj.abs().median()
lines = ["# HCMC: NDVI of the reference polygons, S2 single date (2025-01-31) vs PRISMA / labelling date (2025-03-19)",
         "",
         f"NDVI = (NIR - red) / (NIR + red); S2 B8A and B4; PRISMA bands {wl[red_i].round(1).tolist()} (red) and "
         f"{wl[nir_i].round(1).tolist()} nm (NIR). Polygon mean; a date is used for a polygon only if >= {MIN_VALID:.0%} "
         "of it is valid (Cloud Score+). Adjusted difference = difference minus the median difference of all other "
         f"reference polygons (sensor and processing offset). Changed clearly = |adjusted PRISMA - S2 01-31| > {CLEAR}.",
         "",
         f"Offset (median over all polygons): PRISMA - S2 01-31 {t.d_prisma_s2.median():+.3f}; "
         f"S2 02-28 - S2 01-31 {t.d_0228_0131.median():+.3f}; PRISMA - S2 02-28 {t.d_prisma_0228.median():+.3f}. "
         f"Median |adjusted PRISMA - S2 01-31| over the {len(chk)} checked polygons: {spread:.3f}.",
         f"Cross-check S2 01-31, Earth Engine 10 m vs 30 m grid layer: median |difference| "
         f"{(t.s2_0131_gee_ndvi - t.s2_0131_ndvi).abs().median():.3f}.", ""]

rows = []
for k, g in t.groupby("lcz"):
    c = g.dropna(subset=["d_prisma_s2_adj"])
    rows.append({"class": name[k], "polygons": len(g), "checked": len(c),
                 "|adj| > 0.10": int((c.d_prisma_s2_adj.abs() > 0.1).sum()),
                 f"changed (> {CLEAR})": int(c.changed.sum()),
                 "of which down": int((c.d_prisma_s2_adj < -CLEAR).sum()),
                 "NDVI S2 01-31 median": c.s2_0131_ndvi.median(), "NDVI PRISMA median": c.prisma_0319_ndvi.median(),
                 "adj. median": c.d_prisma_s2_adj.median(), "adj. min": c.d_prisma_s2_adj.min(),
                 "adj. max": c.d_prisma_s2_adj.max()})
tot = pd.DataFrame(rows)
lines += ["## Per class: PRISMA 03-19 minus S2 01-31", "", tot.round(3).to_markdown(index=False), "",
          f"Total: {tot.polygons.sum()} polygons, {tot.checked.sum()} checked, {tot[f'changed (> {CLEAR})'].sum()} "
          "changed clearly.", ""]

cols = ["s2_0131_ndvi", "s2_0228_gee_ndvi", "prisma_0319_ndvi", "d_prisma_s2_adj", "d_0228_0131_adj",
        "d_prisma_0228_adj"]
ch = t[t.changed].sort_values(["lcz", "d_prisma_s2_adj"])[["lcz"] + cols].copy()
ch["lcz"] = ch.lcz.map(name)
lines += [f"## Polygons changed clearly (|adj| > {CLEAR})", "", ch.round(3).to_markdown(), ""]
near = t[(t.d_prisma_s2_adj.abs() > 0.15) & ~t.changed][["lcz"] + cols].copy()
near["lcz"] = near.lcz.map(name)
lines += ["## Near the threshold (0.15 < |adj| <= 0.20)", "", near.round(3).to_markdown(), ""]
miss = t[t.d_prisma_s2_adj.isna()][["lcz", "s2_0131_valid", "prisma_0319_valid", "s2_0228_gee_ndvi"]].copy()
miss["lcz"] = miss.lcz.map(name)
lines += ["## Not checked (a date < 90 % valid)", "", miss.round(3).to_markdown(), ""]

# D: do the polygons that dropped still fit low plants on 2025-01-31?
q = t.groupby("lcz").s2_0131_ndvi.quantile([0.0, 0.25, 0.5, 0.75, 1.0]).unstack().round(3)
q.index = q.index.map(name)
lines += ["## NDVI on S2 01-31 per class (polygon means: min, quartiles, max)", "", q.to_markdown(), ""]
d = t[t.lcz == 14].sort_values("d_prisma_s2_adj")[cols].copy()
lines += ["## D Low plants, all polygons", "", d.round(3).to_markdown(), ""]
C.write_md(OUT / "ndvi.md", lines)