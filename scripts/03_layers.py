"""Align and aggregate every input onto the 30 m grid -> data/processed/<city>/<layer>.tif.
Layers whose raw input is not there yet are skipped with a message."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import src  # first: clears a conflicting PROJ/GDAL install from the environment
import numpy as np
import pandas as pd
import rasterio
from rasterio.merge import merge

from src import aggregate as ag
from src.grid import assert_aligned, bounds, by_strips, load_aoi, load_grid, profile, read_window
from src.io import city_arg, write_raster

cfg = city_arg()
P, g = cfg["paths"], load_grid(cfg)
out, prof = P["processed"], profile(g)
aoi = load_aoi(cfg, g)                                          # PRISMA scene; every layer is NaN outside it
written = []


def save(name, arr, names):
    arr[:, ~aoi] = np.nan
    write_raster(out / f"{name}.tif", arr, prof, names)
    written.append(out / f"{name}.tif")
    print(f"{name}: {arr.shape[0]} bands, {np.isnan(arr).any(0)[aoi].mean():.1%} of the AOI without data")


def gee_parts(name):
    """GEE export file(s) of a layer (Drive splits large exports into parts)."""
    return [p for p in sorted(P["gee"].glob(f"{cfg['city']}_{name}*.tif")) if ".part" not in p.name]


def read_parts(paths, sub):
    """Read one file or a mosaic of parts over a sub-grid. Returns (array, transform, crs)."""
    if len(paths) == 1:
        return read_window(paths[0], sub)
    l, b, r, t = bounds(sub)
    a, tr = merge([str(p) for p in paths], bounds=(l - 100, b - 100, r + 100, t + 100), nodata=-32768)
    a = a.astype("float32")
    a[a == -32768] = np.nan
    with rasterio.open(paths[0]) as s:
        return a, tr, s.crs


# PRISMA: the kept bands of the co-registered TIF (already the grid), named REGION_wavelength
bands = pd.read_csv(P["results"] / "extra" / "prisma_bands.csv")
kept = bands[bands.kept]
with rasterio.open(P["prisma_tif"]) as src:
    a = src.read(kept.tif_band.tolist()).astype("float32")
a[:, (a == 0).all(0)] = np.nan                                  # outside the scene
save("prisma", a, [f"{r}_{w:.2f}" for r, w in zip(kept.region, kept.wavelength)])
del a

# UCPs: BH, BSF (GBA 3 m), ISF (WorldCover 10 m), TCH (ETH 10 m), SVF (20 m)
def ucp(sub):
    gba, tr, crs = read_window(P["gba"], sub)
    bh, bsf = ag.mean_over_positive(gba[0], tr, crs, sub)       # BSF = building-covered fraction
    wc, tr, crs = read_window(P["worldcover"], sub)
    isf = ag.class_share(wc[0], cfg["ucp"]["isf_code"], tr, crs, sub)
    ch, tr, crs = read_window(P["tch"], sub)
    if cfg["ucp"]["tch_nodata"] is not None:
        ch[ch == cfg["ucp"]["tch_nodata"]] = np.nan
    tch, _ = ag.mean_over_positive(ch[0], tr, crs, sub)
    sv, tr, crs = read_window(P["svf"], sub)
    svf = ag.area_mean(sv[0], tr, crs, sub)
    return np.concatenate([bh, bsf, isf, tch, svf])


if all(P[k].exists() for k in ("gba", "worldcover", "tch", "svf")):
    save("ucp", by_strips(g, ucp), ["BH", "BSF", "ISF", "TCH", "SVF"])
else:
    print("ucp: skipped, raw UCPs missing (run scripts/00_fetch.ps1)")

# GEE layers (int16 x 10000 for reflectance / embeddings; S1 linear float)
s2 = cfg["s2"]["bands"]
GEE = {"s2_single": (lambda a, tr, crs, sub: ag.area_mean(a / 10000, tr, crs, sub), s2),
       "s2_composite": (lambda a, tr, crs, sub: np.concatenate([ag.area_mean(a[:18] / 10000, tr, crs, sub),
                                                                ag.area_mean(a[18:], tr, crs, sub)]),
                        [f"{b}_p50" for b in s2] + [f"{b}_iqr" for b in s2] + ["valid_count", "valid_months"]),
       "s1": (lambda a, tr, crs, sub: ag.s1_db(a, tr, crs, sub), ["VV_dB", "VH_dB"]),
       "alphaearth": (lambda a, tr, crs, sub: ag.renorm_unit(ag.area_mean(a / 10000, tr, crs, sub)),
                      [f"A{i:02d}" for i in range(64)])}
for name, (fn, names) in GEE.items():
    parts = gee_parts(name)
    if not parts:
        print(f"{name}: skipped, no export in {P['gee']} (run gee/)")
        continue
    arr = by_strips(g, lambda sub: fn(*read_parts(parts, sub)[:3], sub))
    if name == "s2_composite":                                   # features / QA in separate files
        save("s2_comp", arr[:18], names[:18])
        save("s2_comp_qa", arr[18:], names[18:])
    else:
        save(name, arr, names)

# TESSERA: dequantised float tiles from scripts/00_tessera.py
tiles = sorted(P["tessera"].glob("tessera_30m.tif"))       # written by scripts/00_tessera.py
if tiles:
    arr = by_strips(g, lambda sub: ag.area_mean(*read_parts(tiles, sub), sub))
    save("tessera", arr, [f"T{i:03d}" for i in range(arr.shape[0])])
else:
    print("tessera: skipped, no tiles (run scripts/00_tessera.py)")

assert_aligned(written, g)
