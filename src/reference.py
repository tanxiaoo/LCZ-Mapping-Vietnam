"""Reference polygons: load, rasterize on the grid, polygon table."""
import geopandas as gpd
import numpy as np
import pandas as pd
from rasterio.features import rasterize
from rasterio.transform import Affine

# LCZ codes 1-17 (A-G = 11-17), names and official WUDAPT colours (wudapt.org, LCZ resources)
LCZ = {1: ("1", "Compact high-rise", "#8C0000"), 2: ("2", "Compact mid-rise", "#D10000"),
       3: ("3", "Compact low-rise", "#FF0000"), 4: ("4", "Open high-rise", "#BF4D00"),
       5: ("5", "Open mid-rise", "#FF6600"), 6: ("6", "Open low-rise", "#FF9955"),
       7: ("7", "Lightweight low-rise", "#FAEE05"), 8: ("8", "Large low-rise", "#BCBCBC"),
       9: ("9", "Sparsely built", "#FFCCAA"), 10: ("10", "Heavy industry", "#555555"),
       11: ("A", "Dense trees", "#006A00"), 12: ("B", "Scattered trees", "#00AA00"),
       13: ("C", "Bush, scrub", "#648525"), 14: ("D", "Low plants", "#B9DB79"),
       15: ("E", "Bare rock or paved", "#000000"), 16: ("F", "Bare soil or sand", "#FBF7AE"),
       17: ("G", "Water", "#6A6AFF")}


def lcz_label(c):
    """'3 Compact low-rise', 'E Bare rock or paved', ..."""
    k, n, _ = LCZ[int(c)]
    return f"{k} {n}"


def to_code(v):
    """LCZ value as integer 1-17. The gpkgs use 1-10 and 101-107 for A-G."""
    s = str(v).strip().upper()
    if len(s) == 1 and s in "ABCDEFG":
        return 11 + "ABCDEFG".index(s)
    c = int(float(s))
    return c - 90 if 101 <= c <= 107 else c


def load_polygons(cfg):
    """Pool the original polygons (training + testing) and the added ones.
    pid = 1..N in file order; 'source' = original / added; 'fid' = the feature id stored in the gpkg
    (what QGIS shows; not sequential)."""
    files = [(p, "original") for p in cfg["paths"]["polygons"]] + \
            [(p, "added") for p in sorted(cfg["paths"]["added"].glob("*.gpkg"))]
    parts = []
    for p, src in files:
        d = gpd.read_file(p, engine="pyogrio", fid_as_index=True)
        parts.append(d.assign(source=src, file=p.stem, fid=d.index.values).reset_index(drop=True))
    g = pd.concat(parts, ignore_index=True).to_crs(cfg["crs"])
    g["lcz"] = g[cfg["reference"]["class_field"]].map(to_code)
    g["pid"] = np.arange(1, len(g) + 1)
    return g


def rasterize_polygons(g, grid):
    """Polygon-id raster (0 = none); a pixel belongs to a polygon if its centre is inside."""
    shapes = ((geom, pid) for geom, pid in zip(g.geometry, g.pid))
    return rasterize(shapes, out_shape=(grid["height"], grid["width"]),
                     transform=Affine(*grid["transform"]), fill=0, dtype="int32", all_touched=False)


def polygon_table(g, n_px, n_valid):
    """Polygons, pixels and valid pixels per class and source."""
    d = g.assign(pixels=g.pid.map(n_px).fillna(0), valid=g.pid.map(n_valid).fillna(0))
    t = d.groupby(["lcz", "source"]).agg(polygons=("pid", "size"), pixels=("pixels", "sum"),
                                         valid_pixels=("valid", "sum")).reset_index()
    t = t.pivot_table(index="lcz", columns="source", values=["polygons", "pixels", "valid_pixels"],
                      fill_value=0).astype(int)
    t.columns = [f"{a} ({b})" for a, b in t.columns]
    t.index = [lcz_label(c) for c in t.index]
    t.loc["All"] = t.sum()
    return t.reset_index(names="LCZ")
