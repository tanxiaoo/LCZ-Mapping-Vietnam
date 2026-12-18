"""One-off analysis: HCMC low plants (D) and bare soil (F), S2 single date (Config 1) vs PRISMA (Config 3).
  1. Omission: what the D and F reference pixels are predicted as.
  2. Commission: which reference classes are predicted as D or F.
  3. D-F confusion split by the six F polygons that were still green on 2025-01-31 (NDVI 0.80-0.88, bare on the
     PRISMA date; analysis/a8_hcmc_label_date_ndvi.py) and the other F polygons.
  4. D and F F1 with and without those six polygons (point values; the other classes are unchanged).
Out-of-fold predictions of 07_run_configs.py (all test pixels of the 5 outer folds, pooled); pixel-based and
polygon-balanced (each pixel weighted 1 / valid pixels of its polygon).
Outputs: results/analysis/hcmc_df_confusion/{df_confusion.md, per_polygon.csv}.
Usage: python analysis/a10_hcmc_df_confusion.py"""
import numpy as np
import pandas as pd
from sklearn.metrics import f1_score

import _common as C
from src.io import load_cfg
from src.metrics import polygon_weights

OUT = C.out_dir("hcmc_df_confusion")
GREEN = [37, 87, 122, 142, 143, 145]                 # from a8: F polygons green on the S2 single date
CONF = {1: "S2 single", 3: "PRISMA"}
NAME = {1: "1", 2: "2", 3: "3", 4: "4", 5: "5", 6: "6", 8: "8", 9: "9", 11: "A", 12: "B", 14: "D", 15: "E",
        16: "F", 17: "G"}
D, F = 14, 16
ex = load_cfg("hcmc")["paths"]["results"] / "extra"
oof = {k: pd.read_parquet(ex / f"oof_config{k}.parquet") for k in CONF}
assert oof[1][["row", "col", "pid", "lcz"]].equals(oof[3][["row", "col", "pid", "lcz"]])
ref = oof[1]
w_pol = polygon_weights(ref.pid.values)
green = ref.pid.isin(GREEN).values
pct = lambda x: f"{100 * x:.1f}"

lines = ["# HCMC: low plants (D) and bare soil (F), S2 single date (Config 1) vs PRISMA (Config 3)", "",
         f"Out-of-fold predictions, all test pixels pooled. D: {int((ref.lcz == D).sum())} pixels in "
         f"{ref[ref.lcz == D].pid.nunique()} polygons; F: {int((ref.lcz == F).sum())} pixels in "
         f"{ref[ref.lcz == F].pid.nunique()} polygons, of which {int(green.sum())} pixels in the six polygons still "
         f"green on 2025-01-31 (pid {', '.join(map(str, GREEN))}). Shares in %; polygon-balanced in brackets.", ""]

# 1. omission: reference D / F -> predicted class
for c in (D, F):
    m = (ref.lcz == c).values
    t = {}
    for k, name in CONF.items():
        p = oof[k].pred.values[m]
        wp = w_pol[m]
        t[name] = {NAME[q]: f"{pct((p == q).mean())} ({pct(wp[p == q].sum() / wp.sum())})" for q in sorted(NAME)
                   if ((oof[1].pred.values[m] == q) | (oof[3].pred.values[m] == q)).any()}
    lines += [f"## 1. Reference {NAME[c]}: predicted as (%)", "", pd.DataFrame(t).to_markdown(), ""]

# 2. commission: predicted D / F -> reference class
for c in (D, F):
    t = {}
    for k, name in CONF.items():
        m = (oof[k].pred == c).values
        r, wp = ref.lcz.values[m], w_pol[m]
        t[name] = {NAME[q]: f"{pct((r == q).mean())} ({pct(wp[r == q].sum() / wp.sum())})" for q in sorted(NAME)
                   if ((ref.lcz.values[(oof[1].pred == c).values] == q).any()
                       or (ref.lcz.values[(oof[3].pred == c).values] == q).any())}
        t[name]["pixels predicted"] = str(int(m.sum()))
    lines += [f"## 2. Predicted {NAME[c]}: reference class (%)", "", pd.DataFrame(t).to_markdown(), ""]

# 3. D-F confusion split by the six green polygons
rows = []
for k, name in CONF.items():
    p = oof[k].pred.values
    f_d = (ref.lcz.values == F) & (p == D)
    d_f = (ref.lcz.values == D) & (p == F)
    rows.append({"config": name, "F -> D pixels": int(f_d.sum()), "of which six green": int((f_d & green).sum()),
                 "other F": int((f_d & ~green).sum()), "D -> F pixels": int(d_f.sum()),
                 "six green: % predicted D": pct((p[green] == D).mean()),
                 "six green: % predicted F": pct((p[green] == F).mean()),
                 "other F: % predicted D": pct((p[(ref.lcz.values == F) & ~green] == D).mean()),
                 "other F: % predicted F": pct((p[(ref.lcz.values == F) & ~green] == F).mean())})
t3 = pd.DataFrame(rows).set_index("config").T
tot = {n: rows[i]["F -> D pixels"] + rows[i]["D -> F pixels"] for i, n in enumerate(CONF.values())}
lines += ["## 3. D-F confusion and the six green F polygons (pixels)", "", t3.to_markdown(), "",
          "Share of all D-F confusion (F -> D plus D -> F) from F -> D in the six green polygons: " + "; ".join(
              f"{n} {pct(rows[i]['of which six green'] / tot[n])} % ({rows[i]['of which six green']} of {tot[n]})"
              for i, n in enumerate(CONF.values())), ""]

# 4. F1 of D and F with and without the six polygons
rows = []
for k, name in CONF.items():
    for label, keep in (("all polygons", np.ones(len(ref), bool)), ("without the six", ~green)):
        y, p = ref.lcz.values[keep], oof[k].pred.values[keep]
        for kind, w in (("pixel", None), ("polygon", w_pol[keep])):
            f = f1_score(y, p, labels=[D, F], average=None, sample_weight=w)
            mf = f1_score(y, p, labels=sorted(np.unique(ref.lcz)), average="macro", sample_weight=w)
            rows.append({"config": name, "reference": label, "weighting": kind, "F1 D": round(f[0], 3),
                         "F1 F": round(f[1], 3), "macro-F1": round(mf, 3)})
lines += ["## 4. F1 with and without the six green F polygons (point values)", "",
          pd.DataFrame(rows).to_markdown(index=False), ""]

# per polygon (D and F): share predicted D and F
pp = []
for pid_, g in ref[ref.lcz.isin([D, F])].groupby("pid"):
    idx = g.index
    r = {"pid": pid_, "lcz": NAME[g.lcz.iloc[0]], "pixels": len(g), "green on 01-31": pid_ in GREEN}
    for k, name in CONF.items():
        p = oof[k].pred.loc[idx]
        r[f"{name} %D"], r[f"{name} %F"] = round(100 * (p == D).mean(), 1), round(100 * (p == F).mean(), 1)
        r[f"{name} main other"] = NAME[p[~p.isin([D, F])].mode().iloc[0]] if (~p.isin([D, F])).any() else ""
    pp.append(r)
pp = pd.DataFrame(pp)
pp.to_csv(OUT / "per_polygon.csv", index=False)
lines += ["## Per polygon: % of its pixels predicted D and F", "", pp.to_markdown(index=False), ""]
C.write_md(OUT / "df_confusion.md", lines)
