"""One-off analysis: share of the AOI with at least one valid Sentinel-2 observation in each month of 2025, both cities.
Valid as in the composite (gee/export.py, a1): each S2 L2A image masked with Cloud Score+ cs >= threshold; a pixel
is valid in a month if any image of that month is valid there (the union of the masked images, which equals the
union of the acquisition mosaics). Also the AOI share with any S2 data in the month. Earth Engine, 10 m, grid CRS.
Check: the sum of the monthly valid shares / 100 = the AOI mean of valid months per pixel (a1, at 30 m).
Output: results/analysis/s2_valid_per_month/<city>.csv (cache; --refresh to query again) and valid_per_month.md.
Usage: python analysis/a12_s2_valid_per_month.py [--refresh]"""
import argparse

import _common as C
import pandas as pd

from src.io import load_cfg

p = argparse.ArgumentParser()
p.add_argument("--refresh", action="store_true", help="query Earth Engine again even if the CSVs exist")
args = p.parse_args()
OUT = C.out_dir("s2_valid_per_month")
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
SCALE = 10                      # m, native S2 (as a1 and the composite valid count)


def monthly(cfg):
    ee = C.ee_init()
    y, thr = cfg["dates"]["year"], cfg["s2"]["cs_threshold"]
    aoi = C.ee_aoi(cfg)
    raw = (ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED").filterBounds(aoi)
           .filterDate(f"{y}-01-01", f"{y + 1}-01-01")
           .linkCollection(ee.ImageCollection("GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED"), ["cs"]))
    masked = raw.map(lambda im: im.updateMask(im.select("cs").gte(thr)))
    rows = []
    for m in range(1, 13):
        start = ee.Date.fromYMD(y, m, 1)
        sel = lambda col: col.filterDate(start, start.advance(1, "month")).select("B2")
        n = sel(raw).size().getInfo()
        data = sel(raw).count().gt(0).unmask(0).rename("data")
        valid = sel(masked).count().gt(0).unmask(0).rename("valid")
        r = ee.Image.cat(data, valid).reduceRegion(ee.Reducer.mean(), aoi, SCALE, cfg["crs"], maxPixels=1e9).getInfo()
        rows.append({"month": MONTHS[m - 1], "images": n, "data_pct_of_aoi": 100 * r["data"],
                     "valid_pct_of_aoi": 100 * r["valid"]})
        print(f"  {cfg['city']} {MONTHS[m - 1]}: {n} images, valid {100 * r['valid']:.2f} % of the AOI")
    return pd.DataFrame(rows)


lines = ["# Sentinel-2 2025: AOI share with at least one valid observation per month", "",
         "Valid = Cloud Score+ cs >= threshold on an S2 L2A image of the month (any image). Earth Engine, 10 m, grid CRS, "
         "AOI = PRISMA scene without a 90 m strip along its edges. images = S2 products (tiles) of the month.", ""]
for city, name in C.NAMES.items():
    cfg = load_cfg(city)
    csv = OUT / f"{city}.csv"
    if csv.exists() and not args.refresh:
        df = pd.read_csv(csv)
    else:
        df = monthly(cfg)
        df.to_csv(csv, index=False)
    lines += [f"## {name}", "", f"- Sum of the monthly valid shares / 100 = mean valid months per pixel: "
              f"{df.valid_pct_of_aoi.sum() / 100:.2f}", "",
              df.to_markdown(index=False, floatfmt=("", ".0f", ".2f", ".2f")), ""]
C.write_md(OUT / "valid_per_month.md", lines)
