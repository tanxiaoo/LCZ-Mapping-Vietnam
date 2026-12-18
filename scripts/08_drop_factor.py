"""Drop-factor on Config 3: retrain without one group at a time (VIS, NIR, SWIR1, SWIR2, S1, UCP),
same folds, pixels and nested tuning. Drop = full - reduced, paired 95% CI from the same block bootstrap.
Needs extra/oof_config3.parquet from 07_run_configs.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import src  # first: clears a conflicting PROJ/GDAL install from the environment
import numpy as np
import pandas as pd

from src.io import city_arg
from src.metrics import assess, boot_counts, diff_ci
from src.model import CONFIGS, DROP_GROUPS, load_xy, nested_cv

cfg, args = city_arg(("--groups", dict(nargs="*", default=DROP_GROUPS)))
ex = cfg["paths"]["results"] / "extra"

X, groups, _, px = load_xy(cfg, CONFIGS[3])
y, fold, train, block, pid = px.lcz.values, px.fold.values, px.train.values, px.block.values, px.pid.values
classes = np.sort(np.unique(y))
ub, counts = boot_counts(block, cfg["cv"]["bootstrap"], cfg["seed"])
full = pd.read_parquet(ex / "oof_config3.parquet")
assert (full[["row", "col"]].values == px[["row", "col"]].values).all(), "oof_config3 is out of date: rerun 07"
acc_full, reps_full = assess(y, full.pred.values, block, pid, classes, counts, ub)

rows = []
for gname in args.groups:
    Xd, gd, _, _ = load_xy(cfg, CONFIGS[3], drop=gname)
    print(f"Config 3 without {gname}: {Xd.shape[1]} features")
    pred, ftab = nested_cv(Xd, y, fold, train, gd, cfg)
    ftab.to_csv(ex / f"params_drop_{gname}.csv", index=False)
    acc, reps = assess(y, pred, block, pid, classes, counts, ub)
    for kind in ("pixel", "polygon"):
        d = diff_ci(acc_full[kind], acc[kind], reps_full[kind], reps[kind])
        d = d[d.metric.isin(["OA", "macro_F1"]) | d.metric.str.startswith("F1_")]
        rows.append(d.assign(dropped=gname, kind=kind))
    print(rows[-2][rows[-2].metric.isin(["OA", "macro_F1"])].to_string(index=False))
out = pd.concat(rows)
if (ex / "drop_factor.csv").exists():                            # keep groups not rerun this time
    old = pd.read_csv(ex / "drop_factor.csv")
    out = pd.concat([old[~old.dropped.isin(args.groups)], out])
out.to_csv(ex / "drop_factor.csv", index=False)
