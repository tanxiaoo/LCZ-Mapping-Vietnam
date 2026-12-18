"""One-off analysis: S2 composite (2025) quality, both cities.
  1. Valid observations and valid months per pixel (data/processed/<city>/s2_comp_qa.tif, from 03_layers.py):
     statistics over the AOI, pixels with < min_obs observations; figure of both cities and one per city.
  2. Distribution over the year (GEE): one row per acquisition (date + relative orbit, tiles mosaicked as in
     gee/export.py) with the AOI share covered and valid (Cloud Score+ cs >= threshold); per-month summary.
     The sum of the valid shares equals the AOI mean of valid observations (check against 1).
     Also lists duplicate S2 products (same date, orbit and tile): they fall in one acquisition, so the composite
     counts them once.
Outputs: results/analysis/s2_composite/. The GEE part is cached in <city>_s2_acquisitions.csv (--refresh to query again).
Usage: python analysis/a1_s2_composite.py [--refresh]"""
import argparse
import time

import _common as C
import numpy as np
import pandas as pd

from src.grid import load_aoi, load_grid
from src.io import load_cfg, read_raster
from src.plots import map_context, value_panel

p = argparse.ArgumentParser()
p.add_argument("--refresh", action="store_true", help="query Earth Engine again even if the CSVs exist")
args = p.parse_args()
OUT = C.out_dir("s2_composite")
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
SCALE, BATCH = 10, 4          # m (native S2, as the valid count of the composite), acquisitions per EE request


def describe(v):
    return {"mean": v.mean(), "std": v.std(), "min": v.min(), "P5": np.percentile(v, 5), "P25": np.percentile(v, 25),
            "median": np.median(v), "P75": np.percentile(v, 75), "P95": np.percentile(v, 95), "max": v.max()}


def fmt(x):
    """Integers as such, small shares with 3 significant digits, the rest with 2 decimals."""
    if isinstance(x, str):
        return x
    return f"{x:.0f}" if float(x).is_integer() else f"{x:.3g}" if abs(x) < 0.1 else f"{x:.2f}"


def acquisitions(cfg):
    """DataFrame: date, orbit, tiles, duplicate products, AOI share with data (%), AOI share valid (%)."""
    ee = C.ee_init()
    y, thr = cfg["dates"]["year"], cfg["s2"]["cs_threshold"]
    aoi = C.ee_aoi(cfg)
    raw = (ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED").filterBounds(aoi)
           .filterDate(f"{y}-01-01", f"{y + 1}-01-01")
           .linkCollection(ee.ImageCollection("GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED"), ["cs"]))
    ids = raw.aggregate_array("system:index").getInfo()
    orbits = raw.aggregate_array("SENSING_ORBIT_NUMBER").getInfo()
    groups, tiles = {}, {}
    for i, o in zip(ids, orbits):
        groups.setdefault((i[:8], o), []).append(i)
        tiles.setdefault((i[:8], o, i.split("_")[-1]), []).append(i)
    dup = {}
    for (d, o, _), v in tiles.items():
        dup[(d, o)] = dup.get((d, o), 0) + len(v) - 1
    rows = []
    # valid as in the composite (gee/export.py): each tile masked with Cloud Score+ first, then mosaicked,
    # so in tile overlaps a pixel is valid if any tile is clear there
    masked = raw.map(lambda im: im.updateMask(im.select("cs").gte(thr)))
    for (d, o), v in sorted(groups.items()):
        sel = ee.Filter.inList("system:index", v)
        data = raw.filter(sel).mosaic().select("B2").mask().gt(0).unmask(0)
        valid = masked.filter(sel).mosaic().select("B2").mask().gt(0).unmask(0)
        rows.append(ee.Feature(None, ee.Image.cat(data.rename("data"), valid.rename("valid")).reduceRegion(
            ee.Reducer.mean(), aoi, SCALE, cfg["crs"], maxPixels=1e9)).set(
            {"date": d, "orbit": o, "tiles": len(v), "duplicate_products": dup[(d, o)]}))
    feats = []
    for i in range(0, len(rows), BATCH):
        for attempt in range(5):
            try:
                feats += ee.FeatureCollection(rows[i:i + BATCH]).getInfo()["features"]
                break
            except ee.EEException as e:
                if attempt == 4:
                    raise
                print("  retry:", str(e)[:60])
                time.sleep(10 * (attempt + 1))
        print(f"  {cfg['city']}: {len(feats)}/{len(rows)} acquisitions")
    df = pd.DataFrame([f["properties"] for f in feats])
    df["date"] = pd.to_datetime(df.date, format="%Y%m%d")
    # rounded as stored in the CSV, so counts are the same with or without --refresh
    df["data (% AOI)"], df["valid (% AOI)"] = (100 * df.pop("data")).round(2), (100 * df.pop("valid")).round(2)
    return df.sort_values("date").reset_index(drop=True)[
        ["date", "orbit", "tiles", "duplicate_products", "data (% AOI)", "valid (% AOI)"]]


# 1. valid observations and months per pixel
rows, classes, min_obs, stats, mean_cnt = [], set(), set(), [], {}
for city, name in C.NAMES.items():
    cfg = load_cfg(city)
    proc, g, k = cfg["paths"]["processed"], load_grid(cfg), cfg["s2"]["min_obs"]
    q = read_raster(proc / "s2_comp_qa.tif")[0]
    cnt, mon = np.round(q[0]), np.round(q[1])
    cls = np.unique(pd.read_parquet(proc / "ref_pixels.parquet").lcz)
    ctx = map_context(cfg)
    value_panel([(ctx, [cnt, mon], cnt < k, ["Valid S2 observations, 2025", "Months with valid S2 data (of 12)"])],
                cls, OUT / f"{city}_valid_panel.png", min_obs=k)
    rows.append((ctx, [cnt, mon], cnt < k, [name] * 2))
    classes |= set(cls)
    min_obs.add(k)
    aoi = load_aoi(cfg, g)
    c, mo = cnt[aoi], mon[aoi]
    mean_cnt[city] = c.mean()
    stats.append({"city": name, "AOI pixels (30 m)": aoi.sum(), "AOI (km²)": round(aoi.sum() * 9e-4),
                  "no valid obs. (%)": 100 * (c == 0).mean(),
                  f"< {k} valid obs. (pixels)": (c < k).sum(), f"< {k} valid obs. (%)": 100 * (c < k).mean(),
                  "≤ 3 valid months (pixels)": (mo <= 3).sum(), "≤ 3 valid months (%)": 100 * (mo <= 3).mean(),
                  "12 valid months (%)": 100 * (mo == 12).mean(),
                  **{f"valid obs. {s}": x for s, x in describe(c).items()},
                  **{f"valid months {s}": x for s, x in describe(mo).items()}})
assert len(min_obs) == 1, "both cities must use the same min_obs threshold"
st = pd.DataFrame(stats).map(fmt)
C.write_md(OUT / "s2_composite_stats.md", [
    "# S2 composite (2025): valid observations and valid months per pixel", "",
    "Valid observation = S2 acquisition (date + orbit, tiles mosaicked) with Cloud Score+ >= threshold on the pixel. "
    "Pixels with fewer than the threshold are flagged in the figure, their values are kept. "
    "Statistics over the AOI of each city (PRISMA scene without a 90 m strip along its edges).", "",
    st.set_index("city").T.to_markdown(stralign="right", disable_numparse=True)])
value_panel(rows, sorted(classes), OUT / "Fig_s2_composite_qa.png", OUT / "Fig_s2_composite_qa.tif",
            min_obs=min_obs.pop(), headings=True)

# 2. distribution over the year (GEE)
lines = ["# S2 acquisitions in 2025 over the AOI", "",
         "Acquisition = one date + relative orbit (its tiles mosaicked), as counted in the composite. "
         "Shares refer to the AOI. Valid = Cloud Score+ cs >= threshold. "
         "Clear-equivalent days = sum of the valid shares / 100 = AOI mean of valid observations per pixel. "
         "Duplicate products = more than one product of the same date, orbit and tile; they are merged into one "
         "acquisition, so they are not counted twice.", ""]
for city, name in C.NAMES.items():
    cfg = load_cfg(city)
    csv = OUT / f"{city}_s2_acquisitions.csv"
    if csv.exists() and not args.refresh:
        df = pd.read_csv(csv, parse_dates=["date"])
    else:
        df = acquisitions(cfg)
        df.to_csv(csv, index=False, float_format="%.2f")
    cov = df[df["data (% AOI)"] > 0]
    m = cov.groupby(cov.date.dt.month).agg(acquisitions=("date", "size"),
                                           with_valid_px=("valid (% AOI)", lambda s: (s > 0).sum()),
                                           mostly_clear=("valid (% AOI)", lambda s: (s >= 50).sum()),
                                           clear_eq_days=("valid (% AOI)", lambda s: s.sum() / 100),
                                           mean_valid_pct=("valid (% AOI)", "mean"))
    m = m.reindex(range(1, 13), fill_value=0)
    m.index = MONTHS
    m.loc["Year"] = [m.acquisitions.sum(), m.with_valid_px.sum(), m.mostly_clear.sum(), m.clear_eq_days.sum(),
                     cov["valid (% AOI)"].mean()]
    m = m.astype({c: int for c in ("acquisitions", "with_valid_px", "mostly_clear")})
    m.columns = ["acquisitions", "with valid pixels", "≥ 50 % of AOI valid", "clear-equivalent days",
                 "mean valid share (% AOI)"]
    v = cov["valid (% AOI)"]
    lines += [f"## {name}", "",
              f"- Acquisitions covering the AOI: {len(cov)} (dates: {cov.date.nunique()}; relative orbits: "
              f"{', '.join(str(o) for o in sorted(cov.orbit.unique()))}; full AOI coverage: {(cov['data (% AOI)'] > 99).sum()}); "
              f"tiles: {int(cov.tiles.sum())}; duplicate products: {int(cov.duplicate_products.sum())}",
              f"- With any valid pixel: {(v > 0).sum()}; >= 50 % of the AOI valid: {(v >= 50).sum()}; "
              f">= 90 % valid: {(v >= 90).sum()}; < 1 % valid: {(v < 1).sum()}",
              f"- Clear-equivalent days: {v.sum() / 100:.2f} (AOI mean of valid observations in the composite: "
              f"{mean_cnt[city]:.2f})",
              "- Clearest acquisitions: " + ", ".join(f"{r.date:%d %b} ({r['valid (% AOI)']:.0f} %)" for _, r in
                                                     cov.nlargest(5, "valid (% AOI)").iterrows()), "",
              m.to_markdown(floatfmt=("", ".0f", ".0f", ".0f", ".2f", ".1f")), ""]
C.write_md(OUT / "s2_acquisitions_per_month.md", lines)
