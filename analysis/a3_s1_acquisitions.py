"""One-off analysis: Sentinel-1 acquisitions used for the S1 layer (2025, IW, ascending, the configured relative orbit,
VV + VH), both cities. Same collection and grouping as gee/export.py (src/s1.py): one acquisition per pass
(platform + absolute orbit, slices mosaicked), duplicate products (same platform, datatake and slice) removed.
  - every product with its acquisition and duplicate flag
  - acquisitions per month, gaps between acquisitions
  - observations per pixel over the AOI (each pixel should have every acquisition once)
Outputs: results/analysis/s1_acquisitions/<city>_products.csv, s1_per_month.md. Usage: python analysis/a3_s1_acquisitions.py"""
import _common as C
import pandas as pd

from src import s1 as S1
from src.io import load_cfg

OUT = C.out_dir("s1_acquisitions")
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
ee = C.ee_init()
lines = ["# Sentinel-1 acquisitions in 2025 (S1 layer)", "",
         "IW GRD, ascending, one relative orbit, VV + VH, products intersecting the AOI. Acquisition = one pass "
         "(platform + absolute orbit), its slices mosaicked. Duplicate = second product of the same platform, datatake "
         "and slice; it is removed before the annual median (gee/export.py, src/s1.py).", ""]
per_month = {}
for city, name in C.NAMES.items():
    cfg = load_cfg(city)
    aoi = C.ee_aoi(cfg, wgs84=True)
    col = S1.collection(aoi, cfg)
    df = S1.products(col)
    df.drop(columns="t").to_csv(OUT / f"{city}_products.csv", index=False)
    acq = df[~df.duplicate].groupby("acquisition").agg(date=("date", "min"), platform=("platform", "first"),
                                                       slices=("slice", "size")).sort_values("date")
    n = S1.per_acquisition(col, df).select("VV").count().rename("n")
    h = n.reduceRegion(ee.Reducer.frequencyHistogram(), aoi, 30, maxPixels=1e9).get("n").getInfo()
    tot = sum(h.values())
    gaps = acq.date.diff().dt.days.dropna()
    i = gaps.idxmax()
    m = acq.groupby(acq.date.dt.month).size().reindex(range(1, 13), fill_value=0)
    per_month[name] = m.values.tolist() + [int(m.sum())]
    d = df[df.duplicate]
    lines += [f"## {name} (relative orbit {cfg['s1_orbit']})", "",
              f"- Products: {len(df)}; duplicate products removed: {len(d)}"
              + ("".join(f"\n  - {r.id} ({r.date:%Y-%m-%d}, datatake {r.datatake}, slice {r.slice})" for r in d.itertuples())),
              f"- Acquisitions: {len(acq)} (platforms: {', '.join(f'S1{p} {k}' for p, k in acq.platform.value_counts().sort_index().items())})",
              f"- Gaps between acquisitions: median {gaps.median():.0f} days, min {gaps.min():.0f}, max {gaps.max():.0f} "
              f"({acq.date.shift().loc[i]:%Y-%m-%d} to {acq.date.loc[i]:%Y-%m-%d})",
              "- Observations per pixel in the AOI (one image per acquisition): "
              + ", ".join(f"{k}: {100 * v / tot:.2f} %" for k, v in sorted(h.items())),
              f"- Dates: {', '.join(f'{x:%m-%d}' for x in acq.date)}", ""]
t = pd.DataFrame(per_month, index=MONTHS + ["Year"]).T
lines += ["## Acquisitions per month", "", t.to_markdown(), ""]
C.write_md(OUT / "s1_per_month.md", lines)
