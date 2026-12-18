"""TESSERA v1.1 embeddings (year 2025) -> dequantised -> mean per 30 m grid cell.
Source: public Zarr store https://data.source.coop/tessera/tessera/zarr/v1.1-dclimate/ (group utm48,
10 m pixels on EPSG:32648 with origin (163840, 9338880)); read by HTTP range requests, nothing else stored.
The 30 m grid origin is a multiple of 10 m from that origin, so every 30 m cell is exactly 3 x 3 TESSERA
pixels: the area-weighted mean is the mean of the valid pixels among those 9.
Dequantise: int8 embedding x per-pixel scale (scale NaN = no data).
Writes data/raw/<city>/tessera/tessera_30m.tif (128 bands, float32, on the grid).
Runs in its own environment (zarr 3 + numpy 2, see README):
    .venv-tessera\\Scripts\\python.exe scripts\\00_tessera.py --city hanoi"""
import argparse
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

for _k in ("PROJ_LIB", "PROJ_DATA", "GDAL_DATA"):           # drop a conflicting PostGIS PROJ install
    if "postgresql" in os.environ.get(_k, "").lower():
        os.environ.pop(_k)
import numpy as np
import rasterio
import zarr
from rasterio.transform import Affine

STORE = "https://data.source.coop/tessera/tessera/zarr/v1.1-dclimate/utm48"
X0, Y0, RES = 163840, 9338880, 10            # origin of the utm48 arrays
ROOT = Path(__file__).resolve().parents[1]

p = argparse.ArgumentParser()
p.add_argument("--city", required=True, choices=["hanoi", "hcmc"])
p.add_argument("--year", type=int, default=2025)
p.add_argument("--rows", type=int, default=64, help="30 m rows per strip")
a = p.parse_args()

g = json.load(open(ROOT / "data" / "processed" / a.city / "grid.json"))
assert g["crs"] == "EPSG:32648"
T = Affine(*g["transform"])
c0, r0 = (T.c - X0) / RES, (Y0 - T.f) / RES
assert c0 == int(c0) and r0 == int(r0), "grid origin not on the TESSERA 10 m grid"
c0, r0 = int(c0), int(r0)
W, H = g["width"], g["height"]

z = zarr.open_group(STORE, mode="r")
ti = list(z["time"][:]).index(a.year)
emb, scl = z["embeddings"], z["scales"]

out = ROOT / "data" / "raw" / a.city / "tessera"
out.mkdir(parents=True, exist_ok=True)
prof = dict(driver="GTiff", width=W, height=H, count=128, dtype="float32", crs=g["crs"], transform=T,
            nodata=np.nan, compress="deflate", tiled=True)
def read_strip(ys, xs, n=16):
    """Read a strip as n column pieces in parallel threads (zarr reads the inner chunks of a shard
    one by one, so parallel requests are ~10x faster; more than ~16 threads gets throttled)."""
    edges = np.linspace(xs.start, xs.stop, n + 1).astype(int)
    parts = list(ThreadPoolExecutor(n).map(
        lambda i: (emb[ti, :, ys, edges[i]:edges[i + 1]], scl[ti, ys, edges[i]:edges[i + 1]]), range(n)))
    return (np.concatenate([p[0] for p in parts], axis=2).astype("float32"),
            np.concatenate([p[1] for p in parts], axis=1).astype("float32"))


valid, t0 = 0, time.time()
with rasterio.open(out / "tessera_30m.part.tif", "w", **prof) as dst:
    for R in range(0, H, a.rows):
        h = min(a.rows, H - R)
        ys, xs = slice(r0 + 3 * R, r0 + 3 * (R + h)), slice(c0, c0 + 3 * W)
        q, s = read_strip(ys, xs)                            # (128, 3h, 3W) int8, (3h, 3W) scale
        e = q * s[None]                                      # dequantised
        e = e.reshape(128, h, 3, W, 3)
        with np.errstate(invalid="ignore"):
            m = np.nanmean(e, axis=(2, 4)).astype("float32")  # mean of the valid 10 m pixels per cell
        dst.write(m, window=rasterio.windows.Window(0, R, W, h))
        valid += np.isfinite(m[0]).sum()
        print(f"rows {R + h}/{H}  {time.time() - t0:.0f} s", flush=True)
(out / "tessera_30m.part.tif").replace(out / "tessera_30m.tif")
print(f"written {out / 'tessera_30m.tif'}: {a.year}, {valid / (W * H):.1%} of the grid with data")
