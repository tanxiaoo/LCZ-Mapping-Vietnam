"""One-off analysis: screening of the S2 single date inside the project AOI, both cities.
Every S2 L2A acquisition within +-60 days of the PRISMA date, from the Scene Classification Layer (SCL, 20 m),
tiles of the same day mosaicked:
  covered = share of the AOI with SCL data; cloud = SCL 8, 9, 10 (medium / high probability, thin cirrus) and
  shadow = SCL 3, both as a share of the covered AOI; usable = covered > 95 % and cloud < 5 %.
The SCL is used only to choose the date; the S2 inputs are masked with Cloud Score+.
Outputs: results/analysis/s2_single_date_screening/<city>.csv and screening.md (the Results_Summary tables are made
from the csv by report/Results_Summary/make_s2_cloud_tables.py). Usage: python analysis/a2_s2_single_date_screening.py"""
import datetime as dt

import _common as C
import pandas as pd

from src.io import load_cfg

OUT = C.out_dir("s2_single_date_screening")
WIN, COV_MIN, CLOUD_MAX = 60, 95, 5
ee = C.ee_init()
s2 = ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
lines = ["# S2 single date: acquisitions within ±60 days of the PRISMA date, inside the AOI", "",
         "SCL 20 m, same-day tiles mosaicked. Cov. = AOI covered (%); cloud (SCL 8-10) and shadow (SCL 3) = % of the "
         f"covered AOI. Usable = covered > {COV_MIN} % and cloud < {CLOUD_MAX} %.", ""]
for city, name in C.NAMES.items():
    cfg = load_cfg(city)
    aoi = C.ee_aoi(cfg, wgs84=True)
    p = dt.date.fromisoformat(cfg["dates"]["prisma"])
    col = s2.filterBounds(aoi).filterDate(str(p - dt.timedelta(WIN)), str(p + dt.timedelta(WIN + 1)))
    dates = col.aggregate_array("system:time_start").map(lambda t: ee.Date(t).format("YYYY-MM-dd")).distinct().sort().getInfo()
    rows = []
    for sd in dates:
        day = col.filterDate(sd, ee.Date(sd).advance(1, "day"))
        scl = day.select("SCL").mosaic().unmask(0).clip(aoi)
        h = {int(k): v for k, v in ee.Dictionary(scl.reduceRegion(ee.Reducer.frequencyHistogram(), aoi, 20, maxPixels=1e9)
                                                  .get("SCL")).getInfo().items()}
        tot = sum(h.values())
        valid = tot - h.get(0, 0)
        rows.append({"s2_date": sd, "delta_days": (dt.date.fromisoformat(sd) - p).days,
                     "orbits": " ".join(str(o) for o in sorted(set(day.aggregate_array("SENSING_ORBIT_NUMBER").getInfo()))),
                     "aoi_covered_pct": 100 * valid / tot,
                     "cloud_pct": 100 * sum(h.get(k, 0) for k in (8, 9, 10)) / valid if valid else None,
                     "shadow_pct": 100 * h.get(3, 0) / valid if valid else None})
        print(city, sd, f"{rows[-1]['aoi_covered_pct']:.2f}", rows[-1]["cloud_pct"])
    df = pd.DataFrame(rows)
    df["usable"] = (df.aoi_covered_pct > COV_MIN) & (df.cloud_pct < CLOUD_MAX)
    df["used"] = df.s2_date == cfg["dates"]["s2_single"]
    df.to_csv(OUT / f"{city}.csv", index=False, float_format="%.4f")
    u = df[df.usable]
    lines += [f"## {name} (PRISMA {p}, S2 single date used: {cfg['dates']['s2_single']})", "",
              f"- Acquisitions: {len(df)}; usable: {len(u)} ({', '.join(f'{r.s2_date} ({r.delta_days:+d} d)' for r in u.itertuples())})",
              "", df.to_markdown(index=False, floatfmt=".2f"), ""]
C.write_md(OUT / "screening.md", lines)
