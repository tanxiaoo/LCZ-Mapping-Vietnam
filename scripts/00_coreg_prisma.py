"""Co-register the PRISMA L2D cube to the S2 single-date image with GeFolki (src/coreg.py, the method of the
original notebooks), on the existing 30 m grid (grid.json is not changed).
Used for HCMC, whose Research cube was co-registered to S2 2024-04-16: here the reference is the 2025 single date
(config `coreg`, GEE layer s2_coreg_ref from gee/export.py). Hanoi keeps its Research cube (co-registered to the
same-day S2 2025-11-13 with the same method).
  python scripts/00_coreg_prisma.py --city hcmc              -> paths.prisma_tif + <name>_flow.tif + log (.md)
  python scripts/00_coreg_prisma.py --city hcmc --validate   -> rerun with the old reference (coreg.validate_ref)
                                                                and compare with paths.grid_tif (writes nothing kept)"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import src  # first: clears a conflicting PROJ/GDAL install from the environment
import numpy as np
import rasterio

from src.coreg import coregister, s2_reference_from_10m
from src.grid import load_grid
from src.io import city_arg

cfg, args = city_arg(("--validate", dict(action="store_true")))
P, C, g = cfg["paths"], cfg["coreg"], load_grid(cfg)
p = C["efolki"] | {"band_nm": C["band_nm"]}

if args.validate:                                     # old reference: S2 30 m clip of the notebook, red = band 3
    with rasterio.open(P["raw"] / C["validate_ref"]) as s:
        ref = s.read(3)[:g["height"], :g["width"]].astype("float32")
    out = P["raw"] / "coreg_src" / "coreg_validate.tif"           # deleted after the comparison
    print(f"validation: old reference {C['validate_ref']} -> {out}")
else:
    ref = s2_reference_from_10m(P["gee"] / f"{cfg['city']}_s2_coreg_ref.tif", g)
    out = P["prisma_tif"]
    print(f"reference: S2 L2A B4 of {cfg['dates']['s2_single']} (20 m -> 30 m bilinear) -> {out.name}")

before, after, (u, v) = coregister(P["prisma_he5"], ref, g, out, p)
print("  displacement (px):", {k: round(x, 2) for k, x in before.items()})
print("  residual after (px):", {k: round(x, 2) for k, x in after.items()})

if args.validate:                                     # the port must reproduce the old cube
    with rasterio.open(out) as a, rasterio.open(P["grid_tif"]) as b:
        for i in (10, 34, 100, 150, 200):
            x, y = a.read(i), b.read(i)
            m = (x != 0) | (y != 0)
            print(f"  band {i}: max |new - old| = {np.abs(x - y)[m].max():.2e}, mean |..| = {np.abs(x - y)[m].mean():.2e}")
    out.unlink()
else:
    with rasterio.open(out.with_name(out.stem + "_flow.tif"), "w", driver="GTiff", width=g["width"],
                       height=g["height"], count=2, dtype="float32", crs=g["crs"], compress="deflate",
                       transform=rasterio.transform.Affine(*g["transform"])) as d:
        d.write(np.stack([u, v]).astype("float32"))
        d.set_band_description(1, "u (columns, px)"), d.set_band_description(2, "v (rows, px)")
    log = {"reference": f"S2 L2A B4 {cfg['dates']['s2_single']}", "prisma": cfg["dates"]["prisma"],
           "efolki": C["efolki"], "displacement_px": before, "residual_after_px": after}
    out.with_name(out.stem + "_log.json").write_text(json.dumps(log, indent=1))
    print(f"written {out.name}, {out.stem}_flow.tif, {out.stem}_log.json")
