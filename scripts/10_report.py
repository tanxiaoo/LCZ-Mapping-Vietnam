"""Markdown tables from the results of 07-09: accuracy (pixel / polygon-balanced, with 95% block-bootstrap
CIs), drop-factor, confusion matrices (pixel counts and polygon-balanced, the latter written to
extra/confusion_polygon_config<k>.csv), RF parameters and PCs kept per fold.
(coverage.md comes from 04, reference_polygons.md from 05.)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import src  # first: clears a conflicting PROJ/GDAL install from the environment
import numpy as np
import pandas as pd

from src.io import city_arg
from src.metrics import confusion, polygon_weights
from src.model import CONFIGS, PCA_GROUPS
from src.plots import CONFIG_NAMES
from src.reference import lcz_label

cfg = city_arg()
R = cfg["paths"]["results"]
ex, tb = R / "extra", R / "tables"
done = [k for k in CONFIGS if (ex / f"accuracy_config{k}.csv").exists()]


def fmt(v, lo, hi):
    return f"{v:.3f} [{lo:.3f}, {hi:.3f}]"


def metric_name(m):
    """'F1_3' -> 'F1 3 Compact low-rise'."""
    if "_" in m and m.split("_")[0] in ("P", "R", "F1"):
        k, c = m.split("_")
        return f"{k} {lcz_label(int(c))}"
    return m.replace("_", "-")


# Accuracy tables, one per kind: rows = metrics, columns = configs
for kind, title in (("pixel", "pixel-based"), ("polygon", "polygon-balanced (weight = 1 / valid pixels of the polygon)")):
    cols = {}
    for k in done:
        a = pd.read_csv(ex / f"accuracy_config{k}.csv")
        a = a[a.kind == kind].set_index("metric")
        cols[f"Config {k}"] = [fmt(*a.loc[m, ["value", "ci_low", "ci_high"]]) for m in a.index]
        idx = a.index
    if not done:
        break
    t = pd.DataFrame(cols, index=[metric_name(m) for m in idx])
    order = ["OA", "macro-F1"] + [i for p in ("F1", "P", "R") for i in t.index if i.startswith(p + " ")]
    lines = [f"# Accuracy, {title} ({cfg['city']})", "",
             "Pooled out-of-fold predictions of the nested spatial CV; value [95% CI, 1000-replicate 2 km block bootstrap].",
             "", "Configs: " + "; ".join(f"{k} = {CONFIG_NAMES[k]}" for k in done), "",
             t.loc[order].to_markdown()]
    (tb / f"accuracy_{kind}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

# Drop-factor
if (ex / "drop_factor.csv").exists():
    d = pd.read_csv(ex / "drop_factor.csv")
    d["txt"] = [fmt(*v) for v in d[["drop", "ci_low", "ci_high"]].values]
    lines = [f"# Drop-factor on Config 3 ({cfg['city']})", "",
             "Drop = full Config 3 - Config 3 without the group (positive = the group helps); "
             "paired 95% CI from the same block-bootstrap replicates.", ""]
    for kind in ("pixel", "polygon"):
        t = d[d.kind == kind].pivot(index="metric", columns="dropped", values="txt")
        t = t[[g for g in ["VIS", "NIR", "SWIR1", "SWIR2", "S1", "UCP"] if g in t.columns]]
        t.index = [metric_name(m) for m in t.index]
        lines += [f"## {kind.title()}-based", "", t.loc[["OA", "macro-F1"] + sorted(i for i in t.index if i.startswith("F1 "))]
                  .to_markdown(), ""]
    (tb / "drop_factor.md").write_text("\n".join(lines), encoding="utf-8")

# Extra: confusion matrices (pixel counts from 07; polygon-balanced computed here from the out-of-fold
# predictions with the weights of the accuracy metrics), parameters and PCs kept per fold
conf = {"pixel": {}, "polygon": {}}
for k in done:
    c = pd.read_csv(ex / f"confusion_config{k}.csv", index_col=0)
    oof = ex / f"oof_config{k}.parquet"
    if oof.exists():
        o = pd.read_parquet(oof)
        classes = [int(i) for i in c.index]
        assert (confusion(o.lcz.values, o.pred.values, classes).values == c.values).all(), \
            f"confusion_config{k}.csv does not match oof_config{k}.parquet: rerun 07"
        cw = confusion(o.lcz.values, o.pred.values, classes, polygon_weights(o.pid.values))
        a = pd.read_csv(ex / f"accuracy_config{k}.csv")
        oa = a[(a.kind == "polygon") & (a.metric == "OA")].value.iloc[0]
        assert abs(np.trace(cw.values) / cw.values.sum() - oa) < 1e-9, f"config {k}: polygon OA mismatch"
        cw.to_csv(ex / f"confusion_polygon_config{k}.csv")
        conf["polygon"][k] = cw
    conf["pixel"][k] = c
lines = [f"# Confusion matrices ({cfg['city']}), rows = reference, columns = predicted", "",
         "Pixel-based: pixel counts. Polygon-balanced: each pixel weighted by 1 / valid pixels of its polygon, "
         "so every polygon sums to 1 (row sums = polygons per class).", ""]
for kind, title, ff in (("pixel", "pixel counts", "g"), ("polygon", "polygon-balanced", ".2f")):
    for k, c in conf[kind].items():
        c = c.copy()
        c.index = c.columns = [lcz_label(int(i)) for i in c.index]
        lines += [f"## Config {k}: {CONFIG_NAMES[k]} ({title})", "", c.to_markdown(floatfmt=ff), ""]
(ex / "confusion_matrices.md").write_text("\n".join(lines), encoding="utf-8")

lines, pcs = [f"# RF parameters and PCs kept per outer fold ({cfg['city']})", ""], []
for f in [ex / f"params_config{k}.csv" for k in done] + sorted(ex.glob("params_drop_*.csv")):
    p = pd.read_csv(f)
    lines += [f"## {f.stem.replace('params_', '')}", "", p.to_markdown(index=False, floatfmt=".3f"), ""]
    if any(g in p for g in PCA_GROUPS):
        pcs.append({"run": f.stem.replace("params_", ""),
                    **{g: f"{p[g].min()}–{p[g].max()}" for g in PCA_GROUPS if g in p}})
if pcs:
    lines += ["## Range of PCs kept across folds", "", pd.DataFrame(pcs).to_markdown(index=False)]
(ex / "params_and_pcs.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("tables written in", tb, "and", ex)
