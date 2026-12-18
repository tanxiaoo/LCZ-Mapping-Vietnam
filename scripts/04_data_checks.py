"""Data checks: valid AOI coverage per layer and per config, temporal consistency of the inputs.
(S2 composite valid observations and months: one-off analysis analysis/a1_s2_composite.py.)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import src  # first: clears a conflicting PROJ/GDAL install from the environment
import numpy as np
import pandas as pd

from src.grid import load_aoi, load_grid, save_area
from src.io import city_arg, read_raster
from src.model import CONFIGS
from src.plots import CONFIG_NAMES

cfg = city_arg()
P, g, D = cfg["paths"], load_grid(cfg), cfg["dates"]
proc, tb = P["processed"], P["results"] / "tables"

# AOI = PRISMA scene without its border (01_grid.py); every share and statistic below refers to it
aoi = load_aoi(cfg, g)
with_data = {l: np.isfinite(read_raster(proc / f"{l}.tif")[0]).all(0)
             for l in ["ucp", "s2_single", "s2_comp", "s1", "prisma", "alphaearth", "tessera"]
             if (proc / f"{l}.tif").exists()}
if len(with_data) == 7:                                          # area with data in every layer, for QGIS
    save_area(np.logical_and.reduce(list(with_data.values())), g, proc / "aoi.gpkg", "valid_all_layers")
lines = [f"# Data coverage ({cfg['city']})", "",
         f"AOI = PRISMA scene without its {cfg['aoi_trim_px']}-pixel border: {aoi.sum()} pixels of 30 m ({aoi.sum() * 9e-4:.0f} km²), from `{g['source']}`. "
         "All shares refer to the AOI.", "", "## Valid coverage per layer", "",
         pd.DataFrame({"layer": list(with_data), "valid (% of AOI)": [100 * m[aoi].mean() for m in with_data.values()]})
         .to_markdown(index=False, floatfmt=".1f"), "", "## Valid coverage per config", ""]
rows = []
for k, layers in CONFIGS.items():
    ok = all(l in with_data for l in layers)
    m = np.logical_and.reduce([with_data[l] for l in layers]) if ok else None
    rows.append({"config": f"{k}: {CONFIG_NAMES[k]}", "valid (% of AOI)": 100 * m[aoi].mean() if ok else np.nan})
if len(with_data) == 7:
    rows.append({"config": "all configs (common valid mask)",
                 "valid (% of AOI)": 100 * np.logical_and.reduce(list(with_data.values()))[aoi].mean()})
lines += [pd.DataFrame(rows).to_markdown(index=False, floatfmt=".1f"), ""]
# Temporal consistency of the inputs (reference year 2025)
tc = pd.DataFrame([
    ("PRISMA", D["prisma"], "single scene, co-registered to the S2 single date"), ("S2 single date", D["s2_single"], "single date"),
    ("S2 composite", "2025", "all scenes, CS+ >= 0.60"), ("S1", "2025", "annual median, one image per acquisition, orbit 128 asc."),
    ("AlphaEarth", "2025", "annual embedding"), ("TESSERA", "2025", "annual embedding"),
    ("Reference polygons", D["prisma"], "labelled on the PRISMA date; added polygons labelled for 2025"),
    ("BH, BSF (GBA)", "~2019", "limitation"), ("ISF (WorldCover v200)", "2021", "limitation"),
    ("TCH (ETH canopy height)", "2020", "limitation"), ("SVF (AW3D30 + GBA)", "AW3D30 ~2006-2011", "limitation")],
    columns=["input", "date / period", "note"])
d = (pd.Timestamp(D["s2_single"]) - pd.Timestamp(D["prisma"])).days
lines += ["## Temporal consistency", "", tc.to_markdown(index=False), "",
          f"S2 single date vs PRISMA: {d:+d} days."]
(tb / "coverage.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
