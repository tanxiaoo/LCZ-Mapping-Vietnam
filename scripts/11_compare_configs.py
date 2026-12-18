"""Paired comparison between configs: row minus column with a 95% CI from the same block bootstrap as the
accuracy tables (each replicate resamples the 2 km blocks once, shared by all configs).
Reads only the out-of-fold predictions of 07_run_configs.py; stops if they do not reproduce its accuracy."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import src  # first: clears a conflicting PROJ/GDAL install from the environment
import numpy as np
import pandas as pd

from src.io import city_arg
from src.metrics import assess, boot_counts, diff_ci
from src.model import CONFIGS
from src.plots import CONFIG_NAMES

cfg = city_arg()
ex, tb, n_rep = cfg["paths"]["results"] / "extra", cfg["paths"]["results"] / "tables", cfg["cv"]["bootstrap"]
TABLES = [("macro_F1", "pixel", "Macro-F1, pixel-based", "config_diff_macroF1_pixel.md"),
          ("OA", "pixel", "OA, pixel-based", "config_diff_OA_pixel.md"),
          ("macro_F1", "polygon", "Macro-F1, polygon-balanced", "config_diff_macroF1_polygon.md"),
          ("OA", "polygon", "OA, polygon-balanced", "config_diff_OA_polygon.md")]

missing = [k for k in CONFIGS if not (ex / f"oof_config{k}.parquet").exists()]
if missing:
    sys.exit(f"no out-of-fold predictions for configs {missing}: run 07_run_configs.py first")
oof = {k: pd.read_parquet(ex / f"oof_config{k}.parquet") for k in CONFIGS}

# 1. Same pixels in every config, one set of block draws for all
ref = oof[0]
for k, o in oof.items():
    assert o[["row", "col", "lcz", "pid", "block"]].equals(ref[["row", "col", "lcz", "pid", "block"]]), f"config {k}: other pixels"
y, block, classes = ref.lcz.values, ref.block.values, np.sort(ref.lcz.unique())
ub, counts = boot_counts(block, n_rep, cfg["seed"])

# 2. Scores and replicates per config; values and CIs must equal the existing accuracy tables
acc, reps = {}, {}
for k, o in oof.items():
    acc[k], reps[k] = assess(y, o.pred.values, block, ref.pid.values, classes, counts, ub)
    old = pd.read_csv(ex / f"accuracy_config{k}.csv")
    for kind, a in acc[k].items():
        b = old[old.kind == kind].set_index("metric").loc[a.metric, ["value", "ci_low", "ci_high"]]
        assert np.allclose(a[["value", "ci_low", "ci_high"]], b, atol=1e-9, equal_nan=True), f"config {k} differs from its accuracy table"


# 3. Every pair, row minus column
def cell(d, lo, hi):
    """'+0.015 [−0.010, +0.041]', grey when the CI includes 0."""
    s = f"{d:+.3f} [{lo:+.3f}, {hi:+.3f}]".replace("-", "−")
    return f'<span style="color:grey">{s}</span>' if lo <= 0 <= hi else s


ks, rows = list(CONFIGS), []
for metric, kind, title, name in TABLES:
    t = pd.DataFrame("", index=[f"Config {i}" for i in ks[:-1]], columns=[f"Config {j}" for j in ks[1:]])
    for i in ks:
        for j in ks[ks.index(i) + 1:]:
            d = diff_ci(acc[i][kind], acc[j][kind], reps[i][kind], reps[j][kind]).set_index("metric").loc[metric]
            t.loc[f"Config {i}", f"Config {j}"] = cell(d["drop"], d.ci_low, d.ci_high)
            rows.append(dict(metric=metric, kind=kind, row=i, column=j, diff=d["drop"], ci_low=d.ci_low, ci_high=d.ci_high))
    lines = [f"# Difference between configs: {title} ({cfg['city']})", "",
             "Configs: " + "; ".join(f"{k} = {CONFIG_NAMES[k]}" for k in ks), "", t.to_markdown(), "",
             f"Row minus column; 95% CI from a paired 2 km block bootstrap ({n_rep} replicates); grey = CI includes 0.", "",
             "CIs are not adjusted for multiple comparisons; differences whose CI only marginally excludes zero are interpreted with caution."]
    (tb / name).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("written", tb / name)
pd.DataFrame(rows).to_csv(ex / "config_diff.csv", index=False)
