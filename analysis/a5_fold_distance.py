"""One-off analysis: spatial separation of the folds. For every polygon (with valid pixels), the edge-to-edge
distance to the nearest polygon of the same class in another fold; per class and overall (median, minimum, polygons
closer than 100 m and 500 m, touching). Reads data/processed/<city>/polygons.gpkg and ref_pixels.parquet (06_folds.py).
Outputs: results/analysis/fold_distance/fold_distance.md, <city>_polygons.csv. Usage: python analysis/a5_fold_distance.py"""
import _common as C
import geopandas as gpd
import numpy as np
import pandas as pd

from src.io import load_cfg
from src.reference import lcz_label

OUT = C.out_dir("fold_distance")
lines = ["# Distance between polygons of the same class in different folds", "",
         "Edge-to-edge distance (m) from each polygon to the nearest polygon of the same class in another outer fold "
         "(2 km blocks, 5 folds). Polygons without valid pixels are not in any fold and are left out.", ""]
for city, name in C.NAMES.items():
    proc = load_cfg(city)["paths"]["processed"]
    polys = gpd.read_file(proc / "polygons.gpkg")
    px = pd.read_parquet(proc / "ref_pixels.parquet", columns=["pid", "fold"])
    assert (px.groupby("pid").fold.nunique() == 1).all(), "a polygon is split between folds"
    p = polys.merge(px.groupby("pid").fold.first(), left_on="pid", right_index=True)
    dist = pd.Series(np.nan, index=p.index)
    for k, g in p.groupby("lcz"):
        for f, gf in g.groupby("fold"):
            other = g[g.fold != f]
            if len(other):
                dist[gf.index] = gf.geometry.distance(other.geometry.union_all()).values
    p["distance_m"] = dist
    p[["pid", "lcz", "source", "fold", "distance_m"]].assign(LCZ=p.lcz.map(lcz_label)).to_csv(
        OUT / f"{city}_polygons.csv", index=False, float_format="%.1f")
    v = p.distance_m.dropna()
    t = p.groupby("lcz").distance_m.agg(polygons="count", median="median", min="min",
                                        **{"< 100 m": lambda s: (s < 100).sum(), "< 500 m": lambda s: (s < 500).sum()})
    t.index = [lcz_label(i) for i in t.index]
    t.loc["All"] = [len(v), v.median(), v.min(), (v < 100).sum(), (v < 500).sum()]
    lines += [f"## {name}", "",
              f"- Polygons: {len(polys)}; with a fold: {len(p)}; without a same-class polygon in another fold: "
              f"{int(p.distance_m.isna().sum())}",
              f"- Median {v.median():.0f} m, minimum {v.min():.1f} m; < 100 m: {(v < 100).sum()} ({(v < 100).mean():.0%}); "
              f"< 500 m: {(v < 500).sum()} ({(v < 500).mean():.0%}); touching (0 m): {(v == 0).sum()}", "",
              t.to_markdown(floatfmt=".0f"), ""]
C.write_md(OUT / "fold_distance.md", lines)
