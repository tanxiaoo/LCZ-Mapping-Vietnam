"""Earth Engine inputs, downloaded straight to data/raw/<city>/gee/<city>_<layer>.tif (no Drive).
10 m pixels snapped to the 30 m PRISMA grid (they nest exactly in its cells); -32768 = no data.
  s2_single     S2 SR harmonized on the city date, 9 bands, Cloud Score+ cs >= 0.60, all tiles of that date mosaicked
  s2_composite  all 2025 scenes, same mask: P50 and IQR (P75 - P25) per band, valid count, valid months
  s1            S1 GRD IW ascending, relative orbit 128, VV + VH, 2025 median in linear power over one image per
                acquisition (slices mosaicked, duplicate products removed: src/s1.py)
  alphaearth    Google Satellite Embedding V1 2025, 64 bands
  s2_coreg_ref  S2 L2A B4 of the single date, no cloud mask: reference for scripts/00_coreg_prisma.py (on request)
Reflectance and embeddings are stored as int16 x 10000. Usage:
  python gee/export.py --city hanoi [--layers s2_single s1]"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import src  # first: clears a conflicting PROJ/GDAL install from the environment
import ee
import numpy as np
import rasterio
from rasterio.transform import from_origin

from src import s1 as s1_lib
from src.grid import bounds, load_grid
from src.io import city_arg

LAYERS = ["s2_single", "s2_composite", "s1", "alphaearth"]     # s2_coreg_ref only on request (HCMC co-registration)
cfg, args = city_arg(("--layers", dict(nargs="*", default=LAYERS)),
                     ("--project", dict(default="ee-xiaoo-503606")))
ee.Initialize(project=args.project)
g = load_grid(cfg)
l, b, r, t = bounds(g)
AOI = ee.Geometry.Rectangle([l, b, r, t], cfg["crs"], False)
BANDS = cfg["s2"]["bands"]
NODATA, TILE = -32768, 512


def s2_masked(start, end):
    """S2 SR harmonized, 9 bands, Cloud Score+ cs >= threshold."""
    csp = ee.ImageCollection("GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED")
    return (ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED").filterBounds(AOI).filterDate(start, end)
            .linkCollection(csp, ["cs"])
            .map(lambda im: im.select(BANDS).updateMask(im.select("cs").gte(cfg["s2"]["cs_threshold"]))))


def s2_single():
    d = ee.Date(cfg["dates"]["s2_single"])
    tiles = [x.lstrip("T") for x in cfg["s2_tiles"]]
    col = s2_masked(d, d.advance(1, "day")).filter(ee.Filter.inList("MGRS_TILE", tiles))
    print("  scenes:", col.aggregate_array("system:index").getInfo())
    return col.mosaic().toInt16()


def s2_groups(ids, orbits):
    """{(date, orbit): [product ids]}. Also reports duplicate products (same date, orbit and MGRS tile, e.g. a
    reprocessed copy); they fall in the same group, so the mosaic keeps one and nothing is counted twice."""
    groups, seen = {}, {}
    for i, o in zip(ids, orbits):
        groups.setdefault((i[:8], o), []).append(i)
        seen.setdefault((i[:8], o, i.split("_")[-1]), []).append(i)
    dup = {k: v for k, v in seen.items() if len(v) > 1}
    print(f"  S2 duplicate products (same date, orbit, tile): {len(dup)}"
          + "".join(f"\n    {k}: {v}" for k, v in dup.items()))
    return groups


def per_acquisition(start, end):
    """Cloud-masked S2 with one image per acquisition (date + relative orbit). The tiles of one acquisition
    overlap; without this, tile-overlap strips would count the same observation twice. The grouping is
    read from the plain S2 metadata (cheap); each group is then masked and mosaicked."""
    raw = ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED").filterBounds(AOI).filterDate(start, end)
    ids = raw.aggregate_array("system:index").getInfo()
    orbits = raw.aggregate_array("SENSING_ORBIT_NUMBER").getInfo()
    groups = s2_groups(ids, orbits)
    print(f"  {len(ids)} tiles -> {len(groups)} acquisitions (date + orbit)")
    masked = s2_masked(start, end)
    return ee.ImageCollection.fromImages(
        [masked.filter(ee.Filter.inList("system:index", v)).mosaic()
         .set("system:time_start", ee.Date.parse("yyyyMMdd", d).millis()) for (d, _), v in groups.items()])

def s2_composite():
    y = cfg["dates"]["year"]
    col = per_acquisition(f"{y}-01-01", f"{y + 1}-01-01")
    pct = col.reduce(ee.Reducer.percentile([25, 50, 75]))
    p50 = pct.select([f"{b}_p50" for b in BANDS])
    iqr = (pct.select([f"{b}_p75" for b in BANDS]).subtract(pct.select([f"{b}_p25" for b in BANDS]))
           .rename([f"{b}_iqr" for b in BANDS]))
    count = col.select("B2").count().unmask(0).rename("valid_count")
    months = ee.ImageCollection(ee.List.sequence(1, 12).map(
        lambda m: col.filter(ee.Filter.calendarRange(m, m, "month")).select("B2").count().gt(0).unmask(0)
    )).sum().rename("valid_months")
    return p50.addBands(iqr).toInt16().addBands(count.toInt16()).addBands(months.toInt16())


def s1():
    """Annual median over one image per acquisition (src/s1.py: slices mosaicked, duplicate products removed)."""
    col = s1_lib.collection(AOI, cfg)
    df = s1_lib.products(col)
    print(s1_lib.report(df))
    return s1_lib.per_acquisition(col, df).median().toFloat()


def s2_coreg_ref():
    """Reference for the PRISMA co-registration (scripts/00_coreg_prisma.py): S2 L2A red band (B4) of the single
    date, its tiles mosaicked, no cloud mask (as the L2A reference image used for Hanoi)."""
    d = ee.Date(cfg["dates"]["s2_single"])
    tiles = [x.lstrip("T") for x in cfg["s2_tiles"]]
    col = (ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED").filterBounds(AOI).filterDate(d, d.advance(1, "day"))
           .filter(ee.Filter.inList("MGRS_TILE", tiles)))
    print("  scenes:", col.aggregate_array("system:index").getInfo())
    return col.select(["B4"]).mosaic().toInt16()


def alphaearth():
    y = cfg["dates"]["year"]
    img = (ee.ImageCollection("GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL").filterBounds(AOI)
           .filterDate(f"{y}-01-01", f"{y + 1}-01-01").mosaic())
    return img.multiply(10000).round().toInt16()


def download(img, path):
    """Download img on the 10 m grid in TILE x TILE blocks into one GeoTIFF."""
    W, H = round((r - l) / 10), round((t - b) / 10)
    names = img.bandNames().getInfo()
    img = img.unmask(NODATA)
    float_ = img.bandTypes().getInfo()[names[0]].get("precision") == "float"
    dtype = "float32" if float_ else "int16"
    prof = dict(driver="GTiff", width=W, height=H, count=len(names), dtype=dtype, crs=cfg["crs"],
                transform=from_origin(l, t, 10, 10), nodata=NODATA, compress="deflate", tiled=True)
    blocks = [(x, y) for y in range(0, H, TILE) for x in range(0, W, TILE)]

    def fetch(xy):
        x, y = xy
        w, h = min(TILE, W - x), min(TILE, H - y)
        req = {"expression": img, "fileFormat": "NUMPY_NDARRAY",
               "grid": {"dimensions": {"width": w, "height": h}, "crsCode": cfg["crs"],
                        "affineTransform": {"scaleX": 10, "shearX": 0, "translateX": l + 10 * x,
                                            "shearY": 0, "scaleY": -10, "translateY": t - 10 * y}}}
        for attempt in range(5):
            try:
                a = ee.data.computePixels(req)
                return xy, np.stack([a[n] for n in names]).astype(dtype)
            except Exception as e:
                if attempt == 4:
                    raise
                print("  retry", xy, str(e)[:80])

    with rasterio.open(path, "w", **prof) as dst, ThreadPoolExecutor(8) as pool:
        for i, ((x, y), a) in enumerate(pool.map(fetch, blocks), 1):
            dst.write(a, window=rasterio.windows.Window(x, y, a.shape[2], a.shape[1]))
            if i % 20 == 0 or i == len(blocks):
                print(f"  {i}/{len(blocks)} blocks")
        for i, n in enumerate(names, 1):
            dst.set_band_description(i, n)


out = cfg["paths"]["gee"]
out.mkdir(parents=True, exist_ok=True)
for name in args.layers:
    f = out / f"{cfg['city']}_{name}.tif"
    if f.exists():
        print(f"{name}: exists, skipped ({f.name})")
        continue
    print(f"{name}:")
    download(globals()[name](), f.with_suffix(".part.tif"))
    f.with_suffix(".part.tif").rename(f)
    print(f"  written {f.name} ({f.stat().st_size / 1e6:.0f} MB)")
