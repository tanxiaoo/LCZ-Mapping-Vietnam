"""One-off analysis: reference polygons and pixels per class, both cities: polygons (original, added), valid pixels
(inside the common valid mask), training pixels (the sample of up to 50 per polygon) and polygons per fold.
Reads data/processed/<city>/ref_pixels.parquet (06_folds.py). The Results_Summary reference tables are made from the csv.
Outputs: results/analysis/reference_per_class/<city>.csv, reference_per_class.md. Usage: python analysis/a6_reference_per_class.py"""
import _common as C
import pandas as pd

from src.io import load_cfg
from src.reference import lcz_label

OUT = C.out_dir("reference_per_class")
lines = ["# Reference polygons and pixels per class", "",
         "Polygons with at least one valid pixel. Valid pixels = inside the common valid mask (used for testing); "
         "training = sample of up to 50 pixels per polygon. Folds 1-5 = polygons per outer fold.", ""]
for city, name in C.NAMES.items():
    px = pd.read_parquet(load_cfg(city)["paths"]["processed"] / "ref_pixels.parquet")
    poly = px.drop_duplicates("pid")
    rows = []
    for k in sorted(px.lcz.unique()):
        p = poly[poly.lcz == k]
        rows.append({"lcz": k, "LCZ": lcz_label(k), "polygons original": int((p.source == "original").sum()),
                     "polygons added": int((p.source == "added").sum()), "valid pixels": int((px.lcz == k).sum()),
                     "training pixels": int(px[px.lcz == k].train.sum()),
                     **{f"fold {f + 1}": int((p.fold == f).sum()) for f in range(5)}})
    t = pd.DataFrame(rows)
    tot = t.drop(columns=["lcz", "LCZ"]).sum()
    t = pd.concat([t, pd.DataFrame([{"lcz": 0, "LCZ": "All", **tot.to_dict()}])], ignore_index=True)
    t.to_csv(OUT / f"{city}.csv", index=False)
    lines += [f"## {name}", "", t.drop(columns="lcz").to_markdown(index=False), ""]
C.write_md(OUT / "reference_per_class.md", lines)
