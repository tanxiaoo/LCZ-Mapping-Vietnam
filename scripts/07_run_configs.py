"""Nested spatial CV for configs 0-5: out-of-fold predictions, accuracy with block-bootstrap CIs,
chosen RF parameters and PCs kept per fold. Usage: --city hanoi [--configs 0 3]"""
import hashlib
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import src  # first: clears a conflicting PROJ/GDAL install from the environment
import numpy as np
import pandas as pd

from src.io import city_arg
from src.metrics import assess, boot_counts, confusion
from src.model import CONFIGS, load_xy, nested_cv

cfg, args = city_arg(("--configs", dict(nargs="*", type=int, default=list(CONFIGS))))
proc, ex = cfg["paths"]["processed"], cfg["paths"]["results"] / "extra"


def check_sample(px):
    """The training pixels must be exactly those saved by 06_folds.py (same for every config)."""
    h = hashlib.sha256(px.loc[px.train, ["row", "col"]].values.tobytes()).hexdigest()[:16]
    assert h == (proc / "sample_hash.txt").read_text(), "training sample differs from 06_folds.py"
    return h


for k in args.configs:
    layers = CONFIGS[k]
    if not all((proc / f"ref_{l}.npy").exists() for l in layers):
        print(f"config {k}: skipped, layer(s) missing among {layers} (run 03 and 06)")
        continue
    t0 = time.time()
    X, groups, _, px = load_xy(cfg, layers)
    h = check_sample(px)
    y, fold, train = px.lcz.values, px.fold.values, px.train.values
    print(f"config {k} {layers}: {X.shape[1]} features, {train.sum()} training / {len(y)} test pixels, sample {h}")
    pred, ftab = nested_cv(X, y, fold, train, groups, cfg)
    classes = np.sort(np.unique(y))
    ub, counts = boot_counts(px.block.values, cfg["cv"]["bootstrap"], cfg["seed"])
    acc, _ = assess(y, pred, px.block.values, px.pid.values, classes, counts, ub)
    px.assign(pred=pred)[["row", "col", "pid", "lcz", "block", "fold", "pred"]].to_parquet(ex / f"oof_config{k}.parquet")
    pd.concat([a.assign(kind=kind) for kind, a in acc.items()]).to_csv(ex / f"accuracy_config{k}.csv", index=False)
    ftab.to_csv(ex / f"params_config{k}.csv", index=False)
    confusion(y, pred, classes).to_csv(ex / f"confusion_config{k}.csv")
    oa, f1 = acc["pixel"].set_index("metric").loc[["OA", "macro_F1"], "value"]
    print(f"config {k}: OA {oa:.3f}, macro-F1 {f1:.3f} (pixel), {time.time() - t0:.0f} s")
