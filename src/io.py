"""Read and write rasters and tables, load the city YAML."""
import argparse
from pathlib import Path

import numpy as np
import rasterio
import yaml

ROOT = Path(__file__).resolve().parents[1]


def city_arg(*extra):
    """Parse --city hanoi|hcmc (+ optional extra (flag, kwargs) options).
    Returns the loaded config, or (config, args) when extra options are given."""
    p = argparse.ArgumentParser()
    p.add_argument("--city", required=True, choices=["hanoi", "hcmc"])
    for flag, kw in extra:
        p.add_argument(flag, **kw)
    a = p.parse_args()
    return (load_cfg(a.city), a) if extra else load_cfg(a.city)


def load_cfg(city):
    """Load config/<city>.yaml; paths become absolute Path objects."""
    cfg = yaml.safe_load(open(ROOT / "config" / f"{city}.yaml", encoding="utf-8"))
    P = cfg["paths"]
    for k, v in P.items():
        P[k] = [ROOT / x for x in v] if isinstance(v, list) else ROOT / v
    for k in ("processed", "results"):
        P[k].mkdir(parents=True, exist_ok=True)
    for sub in ("maps", "tables", "extra"):
        (P["results"] / sub).mkdir(exist_ok=True)
    return cfg


def read_raster(path, bands=None):
    """Read bands as float32 with nodata -> NaN; returns (array [b, r, c], profile)."""
    with rasterio.open(path) as src:
        a = src.read(bands, masked=True).astype("float32").filled(np.nan)
        return a, src.profile


def write_raster(path, arr, profile, names=None, dtype="float32"):
    """Write a [b, r, c] (or [r, c]) array on the grid profile, NaN as nodata."""
    arr = arr[None] if arr.ndim == 2 else arr
    prof = dict(profile, count=arr.shape[0], dtype=dtype, compress="deflate", tiled=True,
                nodata=np.nan if dtype.startswith("float") else 0)      # integer rasters: 0 = none
    prof.pop("blockxsize", None), prof.pop("blockysize", None)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(path, "w", **prof) as dst:
        dst.write(arr.astype(dtype))
        for i, n in enumerate(names or [], 1):
            dst.set_band_description(i, str(n))


def save_md(df, path, floatfmt=".3f", index=False, title=None):
    """Save a DataFrame as a markdown table."""
    txt = df.to_markdown(index=index, floatfmt=floatfmt)
    Path(path).write_text((f"# {title}\n\n" if title else "") + txt + "\n", encoding="utf-8")
