"""One-off analysis: where PRISMA gains over the same-day S2 in Hanoi.
  1. Per-class F1 difference Config 3 (PRISMA) minus Config 1 (S2 single date), with the paired 95% CI from the
     same 2 km block bootstrap as the accuracy tables (out-of-fold predictions of 07_run_configs.py).
  2. Per-class F1 drop when each PRISMA region (and S1, UCPs) is removed from Config 3 (from drop_factor.csv
     of 08_drop_factor.py, same bootstrap).
Both weightings. Outputs: results/analysis/hanoi_class_gain/{prisma_minus_s2.csv, drop_per_class.csv, class_gain.md}.
Usage: python analysis/a9_hanoi_class_gain.py"""
import numpy as np
import pandas as pd

import _common as C
from src.io import load_cfg
from src.metrics import assess, boot_counts, diff_ci

OUT = C.out_dir("hanoi_class_gain")
LCZ = {3: "3 Compact low-rise", 4: "4 Open high-rise", 5: "5 Open mid-rise", 6: "6 Open low-rise",
       8: "8 Large low-rise", 12: "B Scattered trees", 14: "D Low plants", 15: "E Bare rock or paved",
       16: "F Bare soil or sand", 17: "G Water"}
KINDS = {"pixel": "pixel-based", "polygon": "polygon-balanced"}

cfg = load_cfg("hanoi")
ex = cfg["paths"]["results"] / "extra"
oof = {k: pd.read_parquet(ex / f"oof_config{k}.parquet") for k in (1, 3)}
ref = oof[1]
assert oof[3][["row", "col", "lcz", "pid", "block"]].equals(ref[["row", "col", "lcz", "pid", "block"]])
y, block, classes = ref.lcz.values, ref.block.values, np.sort(ref.lcz.unique())
ub, counts = boot_counts(block, cfg["cv"]["bootstrap"], cfg["seed"])
acc, reps = {}, {}
for k, o in oof.items():
    acc[k], reps[k] = assess(y, o.pred.values, block, ref.pid.values, classes, counts, ub)
    old = pd.read_csv(ex / f"accuracy_config{k}.csv")      # must reproduce the accuracy tables
    for kind, a in acc[k].items():
        b = old[old.kind == kind].set_index("metric").loc[a.metric, ["value", "ci_low", "ci_high"]]
        assert np.allclose(a[["value", "ci_low", "ci_high"]], b, atol=1e-9, equal_nan=True)

fmt = lambda d, lo, hi: f"{d:+.3f} [{lo:+.3f}, {hi:+.3f}]" + ("" if lo <= 0 <= hi else " *")
metrics = ["OA", "macro_F1"] + [f"F1_{c}" for c in classes]
names = {"OA": "OA", "macro_F1": "Macro-F1", **{f"F1_{c}": LCZ[c] for c in classes}}

# 1. PRISMA minus S2 single date
rows = []
for kind in KINDS:
    d = diff_ci(acc[3][kind], acc[1][kind], reps[3][kind], reps[1][kind]).set_index("metric")
    f1 = {k: a[kind].set_index("metric").value for k, a in acc.items()}
    for m in metrics:
        rows.append(dict(kind=kind, metric=m, s2_single=f1[1][m], prisma=f1[3][m], diff=d.loc[m, "drop"],
                         ci_low=d.loc[m, "ci_low"], ci_high=d.loc[m, "ci_high"]))
gain = pd.DataFrame(rows)
gain.to_csv(OUT / "prisma_minus_s2.csv", index=False)

# 2. drop per class when one group is removed from Config 3
dr = pd.read_csv(ex / "drop_factor.csv")
dr = dr[dr.metric.isin(metrics)]
dr.to_csv(OUT / "drop_per_class.csv", index=False)

lines = ["# Hanoi: per-class F1, PRISMA (Config 3) vs S2 single date (Config 1), and drop-factor per class", "",
         "Paired 95% CI from the same 2 km block bootstrap as the accuracy tables (1000 replicates); "
         "* = CI excludes 0. Not adjusted for multiple comparisons.", ""]
for kind, title in KINDS.items():
    g = gain[gain.kind == kind]
    t = pd.DataFrame({"S2 single": g.s2_single.map("{:.3f}".format).values, "PRISMA": g.prisma.map("{:.3f}".format).values,
                      "PRISMA − S2 [95% CI]": [fmt(a, b, c) for a, b, c in g[["diff", "ci_low", "ci_high"]].values]},
                     index=[names[m] for m in g.metric])
    lines += [f"## 1. PRISMA minus S2 single date, {title}", "", t.to_markdown(), ""]
for kind, title in KINDS.items():
    d = dr[dr.kind == kind]
    t = pd.DataFrame({g: [fmt(*d[(d.dropped == g) & (d.metric == m)][["drop", "ci_low", "ci_high"]].values[0])
                          for m in metrics] for g in ["VIS", "NIR", "SWIR1", "SWIR2", "S1", "UCP"]},
                     index=[names[m] for m in metrics])
    lines += [f"## 2. Drop (full − reduced) when one group is removed from Config 3, {title}", "",
              t.to_markdown(), ""]
C.write_md(OUT / "class_gain.md", lines)
