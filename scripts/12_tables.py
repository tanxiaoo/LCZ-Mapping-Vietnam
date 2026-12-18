"""Tables of the paper in one place: tables/<group>/<ID>_<name>[_<city>][_<weighting>].{csv,md}, indexed in
tables/README.md. Every table is read or computed from the outputs of the pipeline (scripts/02-11) and of the one-off
analyses (analysis/a1-a12); no number is typed by hand. CSV = exact values (full precision, CIs in their own columns);
MD = the same table rounded as in the paper, for reading on GitHub.

--check also compares the tables with report/Results_Summary (its LaTeX tables and the numbers in its results text)
and with the numbers quoted in chapters 3-4 of AG_manuscript/main.tex, and writes tables/CHECK.md.
Run after steps 01-11 and analyses a1-a12 (both cities).
Usage (repo root):  python scripts/12_tables.py [--check]"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import src  # noqa: F401  first: clears a conflicting PROJ/GDAL install from the environment
import numpy as np
import pandas as pd

from src.grid import load_aoi, load_grid
from src.io import load_cfg, read_raster
from src.plots import CONFIG_NAMES, S2_QA, SHORT
from src.reference import lcz_label

ROOT = Path(__file__).resolve().parents[1]
RES, ANA, OUT = ROOT / "results", ROOT / "results" / "analysis", ROOT / "tables"
CITIES = {"hanoi": "Hanoi", "hcmc": "Ho Chi Minh City"}
KINDS = {"pixel": "pixel-based", "polygon": "polygon-balanced"}
METRICS = {"OA": "OA", "macro_F1": "macro-F1"}
CONFIGS = list(range(6))
GROUPS = ["VIS", "NIR", "SWIR1", "SWIR2", "S1", "UCP"]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
GROUP_DIRS = {"data": "Input data", "reference": "Reference data", "accuracy": "Accuracy"}
INDEX = []          # one entry per table, in the order written (README index)


# ---------------------------------------------------------------- helpers
def f(v, d=3):
    """Rounded number as text; no '-0.000'."""
    s = f"{v:.{d}f}"
    return s[1:] if s.startswith("-") and float(s) == 0 else s


def ci(v, lo, hi, d=3):
    return f"{f(v, d)} [{f(lo, d)}, {f(hi, d)}]"


def md_tables(text):
    """Every markdown table in `text` as a DataFrame of strings ('|adj|', '|shift|' kept as one header cell)."""
    blocks, cur = [], []
    for line in text.splitlines() + [""]:
        if line.startswith("|"):
            cur.append(re.sub(r"\|(adj|shift)\|", r"\1", line))
        elif cur:
            blocks.append(cur)
            cur = []
    out = []
    for b in blocks:
        rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in b if not set(l.strip()) <= set("|:- ")]
        out.append(pd.DataFrame(rows[1:], columns=rows[0]))
    return out


def md_section(path, title):
    """Text of `path` under the heading '## title' (up to the next '## ')."""
    return Path(path).read_text(encoding="utf-8").split(f"## {title}")[1].split("\n## ")[0]


def save(id_, group, stem, csv, md, title, note, source, section):
    """Write tables/<group>/<stem>.csv (exact) and .md (rounded) and add the table to the index."""
    d = OUT / group
    d.mkdir(parents=True, exist_ok=True)
    csv.to_csv(d / f"{stem}.csv", index=False)
    body = md if isinstance(md, str) else md.to_markdown(index=False)
    lines = [f"# {id_}. {title}", "", note, "", f"Source: {source}. Manuscript: {section}.", "",
             f"Exact values: [{stem}.csv]({stem}.csv).", "", body]
    (d / f"{stem}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    INDEX.append({"id": id_, "group": group, "stem": stem, "title": title, "source": source, "section": section})


def acc(city, k):
    return pd.read_csv(RES / city / "extra" / f"accuracy_config{k}.csv")


def class_codes(city):
    a = acc(city, 0)
    return sorted(int(m[3:]) for m in a.metric.unique() if m.startswith("F1_"))


def lcz_key(c):
    """Short LCZ key: '3', 'E', ..."""
    return lcz_label(c).split()[0]


# ---------------------------------------------------------------- data
def data_tables():
    # D1 S2 screening around the PRISMA date
    for city, name in CITIES.items():
        s = pd.read_csv(ANA / "s2_single_date_screening" / f"{city}.csv")
        prisma = (pd.to_datetime(s.s2_date.iloc[0]) - pd.Timedelta(days=int(s.delta_days.iloc[0]))).date()
        t = s.rename(columns={"s2_date": "date", "delta_days": "days_from_prisma", "orbits": "orbit"})
        m = t.copy()
        m["aoi_covered_pct"] = m.aoi_covered_pct.map(lambda v: f(v, 1))
        for c in ("cloud_pct", "shadow_pct"):
            m[c] = m[c].map(lambda v: "--" if pd.isna(v) else f(v, 2))
        m["date"] = [f"**{d}**" if u else d for d, u in zip(m.date, m.used)]
        save("D1", "data", f"D1_s2_screening_{city}", t, m,
             f"{name}: Sentinel-2 L2A acquisitions within ±60 days of the PRISMA date",
             f"PRISMA date: {prisma}. Inside the AOI, Scene Classification Layer (20 m), same-day tiles mosaicked. aoi_covered_pct = AOI share "
             "with S2 data; cloud_pct (SCL 8-10) and shadow_pct (SCL 3) = % of the covered AOI. usable = covered > 95 % "
             "and cloud < 5 %; used = the S2 single date of Config 1 (bold).",
             "analysis/a2_s2_single_date_screening.py → results/analysis/s2_single_date_screening/" + f"{city}.csv",
             "3.2 (Sentinel-2)")

    # D2 S2 annual collection: valid observations and months per pixel
    st = md_tables((ANA / "s2_composite" / "s2_composite_stats.md").read_text(encoding="utf-8"))[0]
    st.columns = ["statistic", "hanoi", "hcmc"]
    st[["hanoi", "hcmc"]] = st[["hanoi", "hcmc"]].astype(float)
    save("D2a", "data", "D2a_s2_per_pixel_stats", st, st.assign(**{c: st[c].map(lambda v: f"{v:g}") for c in ("hanoi", "hcmc")}),
         "Sentinel-2 2025: valid observations and valid months per pixel in the AOI (statistics)",
         "Valid observation = one acquisition (date + orbit, tiles mosaicked) with Cloud Score+ ≥ 0.60 on the pixel. "
         "Valid months = months with at least one valid observation.",
         "analysis/a1_s2_composite.py → results/analysis/s2_composite/s2_composite_stats.md", "3.2 (Sentinel-2), Fig. s2_valid")
    rows = []
    for city in CITIES:
        cfg = load_cfg(city)
        q = read_raster(cfg["paths"]["processed"] / "s2_comp_qa.tif")[0]
        aoi = load_aoi(cfg, load_grid(cfg))
        for (bins, labels, _), var, v in zip(S2_QA, ("valid observations", "valid months"), (q[0], q[1])):
            n = np.histogram(np.round(v[aoi]), bins)[0]
            rows += [{"city": city, "variable": var, "class": lab, "pixels": int(c), "pct_of_aoi": 100 * c / n.sum()}
                     for lab, c in zip(labels, n)]
    d = pd.DataFrame(rows)
    w = d.pivot_table(index=["variable", "class"], columns="city", values=["pixels", "pct_of_aoi"], sort=False)
    w.columns = [f"{c}_{v}" for v, c in w.columns]
    w = w.reset_index()[["variable", "class", "hanoi_pixels", "hanoi_pct_of_aoi", "hcmc_pixels", "hcmc_pct_of_aoi"]]
    w = w.astype({"hanoi_pixels": int, "hcmc_pixels": int})
    save("D2b", "data", "D2b_s2_per_pixel_distribution", w,
         w.assign(hanoi_pct_of_aoi=w.hanoi_pct_of_aoi.map(lambda v: f(v, 3)), hcmc_pct_of_aoi=w.hcmc_pct_of_aoi.map(lambda v: f(v, 3))),
         "Sentinel-2 2025: share of the AOI per number of valid observations and of valid months",
         "Classes of Fig. s2_valid (src/plots.py S2_QA). Counts from data/processed/<city>/s2_comp_qa.tif (step 3) within the AOI.",
         "scripts/03_layers.py → data/processed/<city>/s2_comp_qa.tif (same input as analysis/a1_s2_composite.py)",
         "3.2 (Sentinel-2), Fig. s2_valid")

    # D3 S2 acquisitions per month
    rows, md = [], []
    for city, name in CITIES.items():
        a = pd.read_csv(ANA / "s2_composite" / f"{city}_s2_acquisitions.csv", parse_dates=["date"])
        a = a[a["data (% AOI)"] > 0]
        v = a["valid (% AOI)"]
        g = a.assign(month=a.date.dt.month, any=v > 0, half=v >= 50, ce=v / 100).groupby("month").agg(
            acquisitions=("date", "size"), with_valid_pixels=("any", "sum"), ge50pct_aoi_valid=("half", "sum"),
            clear_equivalent_days=("ce", "sum"), max_valid_pct_of_aoi=("valid (% AOI)", "max"))
        g = g.reindex(range(1, 13), fill_value=0)
        g["share_of_valid_obs_pct"] = 100 * g.clear_equivalent_days / g.clear_equivalent_days.sum()
        g.index = MONTHS
        g.loc["Year"] = [g.acquisitions.sum(), g.with_valid_pixels.sum(), g.ge50pct_aoi_valid.sum(),
                         g.clear_equivalent_days.sum(), v.max(), 100.0]
        g = g.astype({c: int for c in ("acquisitions", "with_valid_pixels", "ge50pct_aoi_valid")})
        rows.append(g.rename_axis("month").reset_index().assign(city=city))
        md += [f"## {name}", "", g.rename_axis("month").reset_index().to_markdown(
            index=False, floatfmt=("", ".0f", ".0f", ".0f", ".2f", ".1f", ".1f")), ""]
    t = pd.concat(rows)[["city", "month", "acquisitions", "with_valid_pixels", "ge50pct_aoi_valid",
                         "clear_equivalent_days", "share_of_valid_obs_pct", "max_valid_pct_of_aoi"]]
    save("D3", "data", "D3_s2_acquisitions_per_month", t, "\n".join(md),
         "Sentinel-2 2025: acquisitions per month over the AOI",
         "Acquisition = one date + orbit, tiles mosaicked (as in the composite). with_valid_pixels: any pixel with "
         "Cloud Score+ ≥ 0.60; ge50pct_aoi_valid: at least half of the AOI valid; clear_equivalent_days = sum of the "
         "valid AOI shares (= mean valid observations per pixel); share_of_valid_obs_pct = the month's share of all "
         "valid observations summed over the AOI; max_valid_pct_of_aoi = clearest acquisition of the month.",
         "analysis/a1_s2_composite.py → results/analysis/s2_composite/<city>_s2_acquisitions.csv", "3.2 (Sentinel-2)")

    # D7 AOI share with at least one valid S2 observation per month (written here, numbered after D6)
    v = {c: pd.read_csv(ANA / "s2_valid_per_month" / f"{c}.csv") for c in CITIES}
    t = pd.DataFrame({"month": MONTHS, **{f"{c}_{k}": v[c][k].values for c in CITIES
                                          for k in ("images", "valid_pct_of_aoi")}})
    st = pd.read_csv(OUT / "data" / "D2a_s2_per_pixel_stats.csv").set_index("statistic")
    for c in CITIES:                    # union per month summed over the year = mean valid months per pixel (a1)
        assert abs(t[f"{c}_valid_pct_of_aoi"].sum() / 100 - st.loc["valid months mean", c]) < 0.01, c
    save("D7", "data", "D7_s2_valid_share_per_month", t,
         t.to_markdown(index=False, floatfmt=("", ".0f", ".2f", ".0f", ".2f")),
         "Sentinel-2 2025: share of the AOI with at least one valid observation in each month",
         "Valid = Cloud Score+ ≥ 0.60 on any S2 L2A image of the month (images = S2 products of the month); Earth "
         "Engine, 10 m. Every month has S2 data over the whole AOI. The yearly sum of the shares / 100 equals the AOI "
         f"mean of valid months per pixel of D2a (Hanoi {st.loc['valid months mean', 'hanoi']:g}, HCMC "
         f"{st.loc['valid months mean', 'hcmc']:g}).",
         "analysis/a12_s2_valid_per_month.py → results/analysis/s2_valid_per_month/<city>.csv", "3.2 (Sentinel-2)")

    # D4 S1 acquisitions per month
    cols, info = {}, {}
    for city in CITIES:
        p = pd.read_csv(ANA / "s1_acquisitions" / f"{city}_products.csv", parse_dates=["date"])
        a = p[~p.duplicate].groupby("acquisition").date.min()
        n = a.dt.month.value_counts()
        cols[city] = [int(n.get(m, 0)) for m in range(1, 13)] + [len(a), len(p), int(p.duplicate.sum())]
        info[city] = sorted(p.rel_orbit.unique())
    assert info["hanoi"] == info["hcmc"] == [128], info
    t = pd.DataFrame({"month": MONTHS + ["Year", "products (incl. duplicates)", "duplicate products removed"], **cols})
    save("D4", "data", "D4_s1_acquisitions_per_month", t, t,
         "Sentinel-1 2025: acquisitions per month, ascending relative orbit 128",
         "IW GRD, VV + VH. Acquisition = one pass (platform + absolute orbit), slices mosaicked; duplicate products "
         "(same datatake and slice) removed. Every AOI pixel is observed in every acquisition.",
         "analysis/a3_s1_acquisitions.py → results/analysis/s1_acquisitions/<city>_products.csv", "3.2 (Sentinel-1)")

    # D5 PRISMA bands and PCs per region
    regs, bands = ["VIS", "NIR", "SWIR1", "SWIR2"], {}
    for city in CITIES:
        b = pd.read_csv(RES / city / "extra" / "prisma_bands.csv")
        k = b[b.kept]
        bands[city] = (len(b), k.groupby("region").wavelength.agg(["size", "min", "max"]).loc[regs])
    assert bands["hanoi"][0] == bands["hcmc"][0] and bands["hanoi"][1]["size"].equals(bands["hcmc"][1]["size"])
    n_all, kb = bands["hanoi"]
    t = pd.DataFrame({"region": regs, "bands_kept": kb["size"].values,
                      "wavelength_min_nm": kb["min"].values, "wavelength_max_nm": kb["max"].values})
    for city in CITIES:
        fin = pd.read_csv(RES / city / "extra" / "params_final_config3.csv").iloc[0]
        p = pd.read_csv(RES / city / "extra" / "params_config3.csv")
        t[f"{city}_pcs_final"] = [int(fin[r]) for r in regs]
        t[f"{city}_pcs_folds_min"] = [int(p[r].min()) for r in regs]
        t[f"{city}_pcs_folds_max"] = [int(p[r].max()) for r in regs]
    tot = {c: t[c].sum() for c in t.columns if c.endswith(("bands_kept", "_final", "_min", "_max")) and "wave" not in c}
    t = pd.concat([t, pd.DataFrame([{"region": "All", **tot}])], ignore_index=True)
    m = t.copy()
    for c in ("wavelength_min_nm", "wavelength_max_nm"):
        m[c] = m[c].map(lambda v: "" if pd.isna(v) else f(v, 1))
    save("D5", "data", "D5_prisma_bands_pcs", t, m,
         "PRISMA bands kept and principal components retained per spectral region (Config 3)",
         f"{n_all} bands in the cube; {n_all - int(kb['size'].sum())} removed (5 empty bands, water-vapour and low-SNR "
         f"ranges), {int(kb['size'].sum())} kept. PCs = components explaining 99 % of the variance per region: final "
         "model (all five folds) and range over the five outer CV folds. 'All' row of the fold columns = sums of the "
         "per-region minima / maxima.",
         "scripts/02_prisma_bands.py → results/<city>/extra/prisma_bands.csv; scripts/07_run_configs.py → "
         "params_final_config3.csv, params_config3.csv", "4.2, Table configs")

    # D6 coverage per layer and config (+ mapped share of the final maps)
    for city, name in CITIES.items():
        txt = RES / city / "tables" / "coverage.md"
        lay = md_tables(md_section(txt, "Valid coverage per layer"))[0]
        con = md_tables(md_section(txt, "Valid coverage per config"))[0]
        cfg = load_cfg(city)
        aoi = load_aoi(cfg, load_grid(cfg))
        mapped = {}
        for k in CONFIGS:
            v = read_raster(RES / city / "extra" / f"lcz_config{k}.tif")[0][0][aoi]
            ok = np.isfinite(v) & (v > 0)
            mapped[k] = (100 * ok.mean(), int((~ok).sum()))
        rows = [{"item": "layer", "name": a, "valid_pct_of_aoi": float(b)} for a, b in lay.values]
        for i, (a, b) in enumerate(con.values):
            r = {"item": "config", "name": a, "valid_pct_of_aoi": float(b)}
            if i in mapped:
                r.update(mapped_pct_of_aoi=mapped[i][0], unclassified_pixels=mapped[i][1])
            rows.append(r)
        t = pd.DataFrame(rows)
        m = t.assign(mapped_pct_of_aoi=t.mapped_pct_of_aoi.map(lambda v: "" if pd.isna(v) else f(v, 3)),
                     unclassified_pixels=t.unclassified_pixels.map(lambda v: "" if pd.isna(v) else f"{int(v)}"))
        save("D6", "data", f"D6_coverage_{city}", t, m,
             f"{name}: valid coverage of the AOI per input layer and per configuration",
             "valid_pct_of_aoi = AOI share where the layer (or every predictor of the config) has data, as rounded by "
             "step 4 (1 decimal); 'all configs' = the common valid mask. mapped_pct_of_aoi / unclassified_pixels = "
             "classified share of the final LCZ map (step 9 GeoTIFF), exact.",
             "scripts/04_data_checks.py → results/<city>/tables/coverage.md; scripts/09_final_maps.py → "
             "results/<city>/extra/lcz_config<k>.tif", "4.4")


# ---------------------------------------------------------------- reference data
def reference_tables():
    for city, name in CITIES.items():
        r = pd.read_csv(ANA / "reference_per_class" / f"{city}.csv")
        r.columns = ["lcz", "lcz_label", "polygons_original", "polygons_added", "valid_pixels", "training_pixels",
                     "fold_1", "fold_2", "fold_3", "fold_4", "fold_5"]
        r["lcz"] = r.lcz.map(lambda c: "All" if c == 0 else lcz_key(c))
        r["polygons"] = r.polygons_original + r.polygons_added
        r = r[["lcz", "lcz_label", "polygons", "polygons_original", "polygons_added", "valid_pixels", "training_pixels",
               "fold_1", "fold_2", "fold_3", "fold_4", "fold_5"]]
        save("R1", "reference", f"R1_reference_per_class_{city}", r, r,
             f"{name}: reference polygons and pixels per LCZ class, and polygons per spatial fold",
             "polygons_original = polygons of the original set; polygons_added = polygons added for under-represented "
             "classes. valid_pixels = 30 m pixels inside the common valid mask (all used for testing); training_pixels "
             "= the sample of up to 50 pixels per polygon. fold_1..5 = polygons per outer fold (2 km blocks).",
             "analysis/a6_reference_per_class.py → results/analysis/reference_per_class/" + f"{city}.csv",
             "3.3 (cited: 'full numbers per class'), 4.1")

    vals = {}
    for city in CITIES:
        txt = (RES / city / "extra" / "folds.md").read_text(encoding="utf-8")
        ref, drop, kept = map(int, re.search(r"Reference pixels: (\d+); dropped by the common valid mask: (\d+); kept: (\d+)", txt).groups())
        blocks, folds = map(int, re.search(r"Blocks: 2000 m, (\d+) non-empty; folds: (\d+)", txt).groups())
        train = int(re.search(r"Training sample: (\d+) pixels", txt).group(1))
        vals[city] = [ref, drop, kept, train, blocks, folds]
    t = pd.DataFrame({"quantity": ["reference pixels (polygons rasterised on the 30 m grid)",
                                   "removed by the common valid mask", "kept (valid, used for testing)",
                                   "training sample (≤ 50 per polygon)", "non-empty 2 km blocks", "outer folds"], **vals})
    save("R2", "reference", "R2_reference_pixels_summary", t, t,
         "Reference pixels, common valid mask, training sample and spatial blocks",
         "Common valid mask = pixels with data in every predictor of every configuration, so all configurations use "
         "the same reference pixels.", "scripts/06_folds.py → results/<city>/extra/folds.md", "4.1")

    for city, name in CITIES.items():
        # per-class summary as a5 wrote it (from the exact distances; the per-polygon csv holds them to 0.1 m)
        t = md_tables(md_section(ANA / "fold_distance" / "fold_distance.md", name))[0]
        t.columns = ["lcz_label", "polygons", "median_m", "min_m", "polygons_lt_100m", "polygons_lt_500m"]
        t[t.columns[1:]] = t[t.columns[1:]].apply(pd.to_numeric)
        p = pd.read_csv(ANA / "fold_distance" / f"{city}_polygons.csv")
        p = p[p.fold.notna()]
        n = p.groupby("LCZ").size()
        assert (t.set_index("lcz_label").polygons.drop("All") == n.loc[t.lcz_label[:-1]].values).all()
        t["pct_lt_500m"] = 100 * t.polygons_lt_500m / t.polygons
        t.insert(0, "lcz", [lab.split()[0] for lab in t.lcz_label])
        m = t.assign(pct_lt_500m=t.pct_lt_500m.map(lambda v: f(v, 1)))
        save("R3", "reference", f"R3_fold_distance_{city}", t, m,
             f"{name}: distance from each polygon to the nearest polygon of the same class in another fold",
             "Edge-to-edge distance (m, rounded to 1 m by a5); polygons with valid pixels only. median_m / min_m over "
             "the polygons of the class; pct_lt_500m = share of the polygons closer than 500 m. Distance of every "
             "polygon: results/analysis/fold_distance/<city>_polygons.csv.",
             "analysis/a5_fold_distance.py → results/analysis/fold_distance/fold_distance.md", "4.1")

    nd = ANA / "hcmc_label_date_ndvi"
    t = md_tables(md_section(nd / "ndvi.md", "Per class: PRISMA 03-19 minus S2 01-31"))[0]
    t.columns = ["lcz_label", "polygons", "checked", "n_abs_adj_gt_0.10", "n_changed_abs_adj_gt_0.20", "n_changed_down",
                 "ndvi_s2_20250131_median", "ndvi_prisma_20250319_median", "adj_diff_median", "adj_diff_min", "adj_diff_max"]
    t[t.columns[1:]] = t[t.columns[1:]].apply(pd.to_numeric)
    head = (nd / "ndvi.md").read_text(encoding="utf-8").split("## ")[0].strip().splitlines()
    note = " ".join(l for l in head[1:] if l.strip())
    save("R4a", "reference", "R4a_hcmc_ndvi_per_class", t, t,
         "HCMC: NDVI of the reference polygons, Sentinel-2 single date (2025-01-31) vs PRISMA date (2025-03-19), per class",
         note, "analysis/a8_hcmc_label_date_ndvi.py → results/analysis/hcmc_label_date_ndvi/ndvi.md", "3.3, Fig. f_polygons")
    p = pd.read_csv(nd / "polygons.csv")
    c = p[p.changed].assign(lcz_label=lambda x: x.lcz.map(lcz_label))
    c = c[["pid", "lcz_label", "source", "s2_0131_ndvi", "s2_0228_gee_ndvi", "prisma_0319_ndvi", "d_prisma_s2_adj"]] \
        .sort_values(["lcz_label", "d_prisma_s2_adj"])
    save("R4b", "reference", "R4b_hcmc_ndvi_changed_polygons", c, c.to_markdown(index=False, floatfmt=".3f"),
         "HCMC: reference polygons whose NDVI changed clearly between the Sentinel-2 single date and the PRISMA date",
         "Changed clearly = |adjusted PRISMA − S2 2025-01-31 difference| > 0.20 (adjusted = minus the median difference "
         "of all polygons). s2_0228_gee_ndvi = S2 2025-02-28 (empty where < 90 % valid). The six bare soil (F) polygons "
         "are those of Fig. f_polygons.",
         "analysis/a8_hcmc_label_date_ndvi.py → results/analysis/hcmc_label_date_ndvi/polygons.csv", "3.3, Fig. f_polygons")


# ---------------------------------------------------------------- accuracy
NOTE_ACC = ("Pooled out-of-fold predictions of the nested spatial CV (5 folds, 2 km blocks); 95 % CI from a "
            "1,000-replicate 2 km block bootstrap. Pixel-based: every test pixel counts once; polygon-balanced: each "
            "pixel weighted by 1 / valid pixels of its polygon. Configs: "
            + "; ".join(f"{k} = {CONFIG_NAMES[k]}" for k in CONFIGS) + ".")


def accuracy_tables():
    for city, name in CITIES.items():
        ex = RES / city / "extra"
        A = {k: acc(city, k) for k in CONFIGS}

        # A1 OA and macro-F1
        rows = [{"config": k, "config_name": SHORT[k], "weighting": kind, "metric": m, **A[k][(A[k].kind == kind) & (A[k].metric == m)]
                 [["value", "ci_low", "ci_high"]].iloc[0].to_dict()} for k in CONFIGS for kind in KINDS for m in METRICS]
        t = pd.DataFrame(rows)
        m = pd.DataFrame({"config": [f"{k} {SHORT[k]}" for k in CONFIGS]})
        for kind in KINDS:
            for mt, ml in METRICS.items():
                s = t[(t.weighting == kind) & (t.metric == mt)].reset_index(drop=True)
                best = s.value.idxmax()
                m[f"{ml} ({kind})"] = [("**%s**" if i == best else "%s") % ci(r.value, r.ci_low, r.ci_high)
                                       for i, r in s.iterrows()]
        save("A1", "accuracy", f"A1_oa_macrof1_{city}", t, m, f"{name}: overall accuracy and macro-F1 per configuration",
             NOTE_ACC + " Bold = best per column.", "scripts/07_run_configs.py → results/<city>/extra/accuracy_config<k>.csv",
             "4.5; Sect. 5 (in revision)")

        # A2 pairwise differences
        d = pd.read_csv(ex / "config_diff.csv")
        for mt, ml in METRICS.items():
            for kind in KINDS:
                s = d[(d.metric == mt) & (d.kind == kind)]
                rows, grid = [], {}
                for i in CONFIGS:
                    for j in CONFIGS:
                        if i == j:
                            continue
                        r = s[(s.row == min(i, j)) & (s.column == max(i, j))].iloc[0]
                        v, lo, hi = (r["diff"], r.ci_low, r.ci_high) if i < j else (-r["diff"], -r.ci_high, -r.ci_low)
                        rows.append({"row_config": i, "column_config": j, "diff_row_minus_column": v, "ci_low": lo,
                                     "ci_high": hi, "significant": not (lo <= 0 <= hi)})
                        grid[(i, j)] = ci(v, lo, hi) if not (lo <= 0 <= hi) else f"*{ci(v, lo, hi)}*"
                t = pd.DataFrame(rows)
                m = pd.DataFrame({"row − column": [f"{i} {SHORT[i]}" for i in CONFIGS],
                                  **{str(j): [grid.get((i, j), "—") for i in CONFIGS] for j in CONFIGS}})
                save("A2", "accuracy", f"A2_diff_{mt.lower().replace('_', '')}_{city}_{kind}", t, m,
                     f"{name}: paired difference in {ml} between configurations, {KINDS[kind]}",
                     "Row minus column, with the paired 95 % CI (the same bootstrap replicates for every config). "
                     "significant = CI excludes 0; *italics* in this view = CI includes 0. Configs: "
                     + "; ".join(f"{k} = {SHORT[k]}" for k in CONFIGS) + ".",
                     "scripts/11_compare_configs.py → results/<city>/extra/config_diff.csv", "4.5; Sect. 5 (in revision)")

        # A3 per-class F1, precision, recall
        codes = class_codes(city)
        for key, pre, title in (("f1", "F1", "F1-score"), ("precision", "P", "precision (user's accuracy)"),
                                ("recall", "R", "recall (producer's accuracy)")):
            for kind in KINDS:
                rows = []
                for c in codes:
                    for k in CONFIGS:
                        a = A[k][(A[k].kind == kind) & (A[k].metric == f"{pre}_{c}")].iloc[0]
                        rows.append({"lcz": lcz_key(c), "lcz_label": lcz_label(c), "config": k,
                                     "value": a.value, "ci_low": a.ci_low, "ci_high": a.ci_high})
                t = pd.DataFrame(rows)
                m = []
                for c in codes:
                    s = t[t.lcz == lcz_key(c)].reset_index(drop=True)
                    best = s.value.idxmax()
                    m.append({"LCZ": lcz_label(c), **{f"{k} {SHORT[k]}": ("**%s**" if i == best else "%s")
                                                      % ci(r.value, r.ci_low, r.ci_high, 2) for i, (k, r) in
                                                      enumerate(zip(s.config, s.itertuples()))}})
                save("A3", "accuracy", f"A3_{key}_{city}_{kind}", t, pd.DataFrame(m),
                     f"{name}: per-class {title}, {KINDS[kind]}", NOTE_ACC + " Bold = best per class.",
                     "scripts/07_run_configs.py → results/<city>/extra/accuracy_config<k>.csv", "4.5; Sect. 5 (in revision)")

        # A4 confusion matrices
        for kind, fn, ff in (("pixel", "confusion_config{}.csv", "g"), ("polygon", "confusion_polygon_config{}.csv", ".2f")):
            rows, md = [], []
            for k in CONFIGS:
                c = pd.read_csv(ex / fn.format(k), index_col=0)
                c.columns = c.columns.astype(int)
                for r in c.index:
                    for p in c.columns:
                        rows.append({"config": k, "reference_lcz": lcz_key(r), "predicted_lcz": lcz_key(p),
                                     "value": c.loc[r, p]})
                v = c.copy()
                v.index = [lcz_label(i) for i in v.index]
                v.columns = [lcz_key(i) for i in v.columns]
                md += [f"## Config {k}: {CONFIG_NAMES[k]}", "", v.rename_axis("reference \\ predicted").to_markdown(floatfmt=ff), ""]
            unit = ("pixel counts" if kind == "pixel" else
                    "sum of polygon weights (1 / valid pixels of the polygon): every polygon sums to 1, so a row sums "
                    "to the number of polygons of the class")
            save("A4", "accuracy", f"A4_confusion_{city}_{kind}", pd.DataFrame(rows), "\n".join(md),
                 f"{name}: confusion matrices of the six configurations, {KINDS[kind]}",
                 f"Rows = reference, columns = predicted; pooled out-of-fold predictions of the five test folds; {unit}.",
                 "scripts/07_run_configs.py → confusion_config<k>.csv (pixel); scripts/10_report.py → "
                 "confusion_polygon_config<k>.csv (polygon), results/<city>/extra/", "4.5; Sect. 5 (in revision)")

        # A5 drop-factor
        d = pd.read_csv(ex / "drop_factor.csv").rename(columns={"kind": "weighting", "drop": "drop_full_minus_reduced"})
        d["significant"] = ~((d.ci_low <= 0) & (0 <= d.ci_high))
        d = d[["dropped", "weighting", "metric", "drop_full_minus_reduced", "ci_low", "ci_high", "significant"]]
        d["metric"] = d.metric.map(lambda x: x if not x.startswith("F1_") else f"F1_{lcz_key(int(x[3:]))}")

        def cell(r, dd=3):
            s = ci(r.drop_full_minus_reduced, r.ci_low, r.ci_high, dd)
            return s if r.significant else f"*{s}*"
        m = pd.DataFrame({"group removed": GROUPS})
        for kind in KINDS:
            for mt, ml in METRICS.items():
                m[f"{ml} ({kind})"] = [cell(d[(d.dropped == g) & (d.weighting == kind) & (d.metric == mt)].iloc[0]) for g in GROUPS]
        md = [m.to_markdown(index=False), ""]
        for kind in KINDS:
            pc = pd.DataFrame({"LCZ": [lcz_label(c) for c in codes],
                               **{g: [cell(d[(d.dropped == g) & (d.weighting == kind) & (d.metric == f"F1_{lcz_key(c)}")].iloc[0], 2)
                                      for c in codes] for g in GROUPS}})
            md += [f"## Per-class F1 drop, {KINDS[kind]}", "", pc.to_markdown(index=False), ""]
        save("A5", "accuracy", f"A5_drop_factor_{city}", d, "\n".join(md),
             f"{name}: drop-factor on Config 3 (PRISMA + S1 + UCPs)",
             "Drop = full Config 3 − Config 3 retrained without the group (positive = the group helps), same folds, "
             "pixels and tuning; paired 95 % CI from the same bootstrap replicates. significant = CI excludes 0; "
             "*italics* = CI includes 0. The CSV also holds the per-class F1 drops (metric F1_<LCZ>).",
             "scripts/08_drop_factor.py → results/<city>/extra/drop_factor.csv", "4.6; Sect. 5 (in revision)")


# ---------------------------------------------------------------- README index
def readme():
    lines = ["# Result tables", "",
             "All tables of the paper (Hanoi and Ho Chi Minh City), grouped by topic. Every table is generated by "
             "[`scripts/12_tables.py`](../scripts/12_tables.py) from the outputs of the mapping pipeline (`scripts/`) and "
             "of the one-off analyses (`analysis/`); no number is typed by hand. Each table comes as:", "",
             "- `<stem>.csv`: exact values; confidence intervals in their own columns (`ci_low`, `ci_high`);",
             "- `<stem>.md`: the same table rounded as in the paper, readable on GitHub.", "",
             "File names: `<group>/<ID>_<name>[_<city>][_<weighting>]`, city = `hanoi` | `hcmc`, weighting = "
             "`pixel` (every test pixel counts once) | `polygon` (each pixel weighted by 1 / valid pixels of its polygon, "
             "so every polygon counts equally).", "",
             "Configurations: " + "; ".join(f"{k} = {CONFIG_NAMES[k]}" for k in CONFIGS) + ". Accuracy = pooled "
             "out-of-fold predictions of a nested spatial cross-validation (2 km blocks, 5 folds); 95 % CIs from a "
             "1,000-replicate block bootstrap, paired between configurations.", "",
             "Manuscript sections refer to `AG_manuscript/main.tex`: 3.2 Datasets, 3.3 Reference polygons, "
             "4.1 Training-sample generation, 4.2 Predictor extraction, 4.4 Raster prediction, 4.5 Accuracy "
             "assessment, 4.6 Drop-factor analysis; Section 5 (results) is being revised.", "",
             "To regenerate (after pipeline steps 01–11 for both cities and analyses a1–a12): "
             "`python scripts/12_tables.py`; add `--check` to compare the tables with `report/Results_Summary` and the "
             "manuscript ([CHECK.md](CHECK.md)).", ""]
    for g, gt in GROUP_DIRS.items():
        lines += [f"## {gt} (`{g}/`)", "", "| ID | Table | Files | Made by (script → input) | Manuscript |",
                  "|---|---|---|---|---|"]
        ent = [e for e in INDEX if e["group"] == g]
        seen = {}
        for e in ent:                                  # one row per ID + title pattern
            key = (e["id"], re.sub(r"^(Hanoi|Ho Chi Minh City): ", "", e["title"]))
            seen.setdefault(key, []).append(e)
        for (id_, title), es in seen.items():
            files = ", ".join(f"[{e['stem']}]({g}/{e['stem']}.md) ([csv]({g}/{e['stem']}.csv))" for e in es)
            src = es[0]["source"]
            if len(es) > 1:                            # one row for both cities
                src = re.sub(r"(hanoi|hcmc)(?=[_.])", "<city>", src)
            src = src.replace("<", "&lt;").replace(">", "&gt;")
            lines.append(f"| {id_} | {title[0].upper() + title[1:]} | {files} | {src} | {es[0]['section']} |")
        lines.append("")
    lines += ["## CSV layouts", "",
              "- Wide tables (D1–D6, R1–R4): one row per item, units in the column names (`_pct`, `_m`, `_nm`).",
              "- A1, A3: long format, one row per config × (weighting, metric) or class × config: `value`, `ci_low`, `ci_high`.",
              "- A2: one row per ordered pair of configs: `diff_row_minus_column`, paired CI, `significant` (CI excludes 0).",
              "- A4: one row per config × reference class × predicted class: `value` (pixel count or sum of polygon weights).",
              "- A5: one row per removed group × weighting × metric (OA, macro_F1, F1_<LCZ>): `drop_full_minus_reduced`, "
              "paired CI, `significant`.", ""]
    (OUT / "README.md").write_text("\n".join(lines), encoding="utf-8")


# ================================================================ check
def tex_tokens(path, first_is_label=True):
    """Numbers (as text) and dates of the body of a generated LaTeX table, in reading order; label cells skipped."""
    txt = Path(path).read_text(encoding="utf-8")
    body = txt.split(r"\midrule", 1)[1].split(r"\bottomrule")[0]
    toks = []
    for line in body.split("\\\\"):
        cells = line.replace(r"\midrule", "").split("&")[1 if first_is_label else 0:]
        for c in cells:
            s = c.replace(r"\textminus{}", "-").replace("{,}", "").replace("$-$", "-").replace("$", "")
            s = re.sub(r"\\(cellcolor|color)\{[^}]*\}", "", s)
            s = re.sub(r"\\(textbf|footnotesize|scriptsize|quad)", "", s).replace("{", "").replace("}", "").strip()
            if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
                toks.append(s)
            elif not re.search(r"[A-Za-z]", s):
                toks += re.findall(r"[-+]?\d+(?:\.\d+)?", s.replace("--", " "))
    return toks


def same(tok, val):
    """Rounded LaTeX token equals the exact value (or date string)."""
    if isinstance(val, str):
        return tok == val
    d = len(tok.split(".")[1]) if "." in tok else 0
    return abs(float(tok) - float(val)) <= 0.5 * 10 ** -d + 1e-9


def expected_tex():
    """{tex file name: [values in the order make_tables.py writes them]}, read back from tables/."""
    T = lambda g, s: pd.read_csv(OUT / g / f"{s}.csv")
    MK = [("OA", "pixel"), ("macro_F1", "pixel"), ("OA", "polygon"), ("macro_F1", "polygon")]
    e = {}
    for city in CITIES:
        a1 = T("accuracy", f"A1_oa_macrof1_{city}")
        e[f"{city}_accuracy.tex"] = [x for k in CONFIGS for mt, kd in MK for x in
                                     a1[(a1.config == k) & (a1.metric == mt) & (a1.weighting == kd)][["value", "ci_low", "ci_high"]].iloc[0]]
        for kd in KINDS:
            for key, name in (("f1", "class"), ("precision", "precision"), ("recall", "recall")):
                a3 = T("accuracy", f"A3_{key}_{city}_{kd}")
                e[f"{city}_{name}_{kd}.tex"] = [x for r in a3.itertuples() for x in (r.value, r.ci_low, r.ci_high)]
            for mt in METRICS:
                a2 = T("accuracy", f"A2_diff_{mt.lower().replace('_', '')}_{city}_{kd}")
                e[f"{city}_diff_{'OA' if mt == 'OA' else 'F1'}_{kd}.tex"] = [
                    x for r in a2.itertuples() for x in (r.diff_row_minus_column, r.ci_low, r.ci_high)]
        a5 = T("accuracy", f"A5_drop_factor_{city}")
        e[f"{city}_drop.tex"] = [x for g in GROUPS for mt, kd in MK for x in
                                 a5[(a5.dropped == g) & (a5.metric == mt) & (a5.weighting == kd)]
                                 [["drop_full_minus_reduced", "ci_low", "ci_high"]].iloc[0]]
        r1 = T("reference", f"R1_reference_per_class_{city}")
        e[f"{city}_reference.tex"] = [x for r in r1.itertuples() for x in
                                      [r.polygons_original] + ([r.polygons_added] if (r.polygons_added or r.lcz == "All") else [])
                                      + [r.valid_pixels, r.training_pixels, r.fold_1, r.fold_2, r.fold_3, r.fold_4, r.fold_5]]
        d6 = T("data", f"D6_coverage_{city}")
        lay, con = d6[d6.item == "layer"].valid_pct_of_aoi.tolist(), d6[d6.item == "config"].valid_pct_of_aoi.tolist()
        e[f"{city}_coverage.tex"] = [x for a, b in zip(lay, con) for x in (a, b)]
        r3 = T("reference", f"R3_fold_distance_{city}")
        e[f"{city}_fold_distance.tex"] = [x for r in r3.itertuples() for x in
                                          (r.polygons, r.median_m, r.min_m, r.polygons_lt_100m, r.polygons_lt_500m)]
        d1 = T("data", f"D1_s2_screening_{city}")
        cells = [[r.date, r.days_from_prisma, r.aoi_covered_pct] + [v for v in (r.cloud_pct, r.shadow_pct) if pd.notna(v)]
                 for r in d1.itertuples()]
        half = (len(cells) + 1) // 2
        left, right = cells[:half], cells[half:] + [[]] * (2 * half - len(cells))
        e[f"{city}_s2_cloud.tex"] = [x for a, b in zip(left, right) for x in a + b]
    st = T("data", "D2a_s2_per_pixel_stats").set_index("statistic")
    keys = ["valid obs. mean", "valid obs. min", "valid obs. P5", "valid obs. median", "valid obs. P95", "valid obs. max",
            "< 5 valid obs. (pixels)", "valid months mean", "valid months min", "valid months median", "valid months max",
            "≤ 3 valid months (pixels)", "12 valid months (%)"]
    e["s2_composite_stats.tex"] = [x for k in keys for x in st.loc[k, ["hanoi", "hcmc"]]]
    d3 = T("data", "D3_s2_acquisitions_per_month")
    e["s2_per_month.tex"] = [x for mo in MONTHS + ["Year"] for c in CITIES for x in
                             d3[(d3.city == c) & (d3.month == mo)][["acquisitions", "with_valid_pixels", "ge50pct_aoi_valid",
                                                                    "clear_equivalent_days"]].iloc[0]]
    d4 = T("data", "D4_s1_acquisitions_per_month").set_index("month")
    e["s1_per_month.tex"] = [x for c in CITIES for x in
                             [d4.loc["products (incl. duplicates)", c], d4.loc["duplicate products removed", c]]
                             + [d4.loc[m, c] for m in MONTHS] + [d4.loc["Year", c]]]
    d5 = T("data", "D5_prisma_bands_pcs")
    ex = []
    for r in d5.itertuples():
        ex.append(r.bands_kept)
        for c in CITIES:
            fin, lo, hi = getattr(r, f"{c}_pcs_final"), getattr(r, f"{c}_pcs_folds_min"), getattr(r, f"{c}_pcs_folds_max")
            ex += [fin] if (lo == hi or r.region == "All") else [fin, lo, hi]
    e["prisma_pcs.tex"] = ex
    return e


def check_results_summary(rep):
    """Report tables (LaTeX) vs tables/, value by value."""
    tdir = ROOT / "report" / "Results_Summary" / "tables"
    rep += ["## 1. Results_Summary tables vs tables/", "",
            "Each LaTeX table of `report/Results_Summary/tables/` (rerun `make_tables.py` and `make_s2_cloud_tables.py` "
            "first) is read number by number and compared with the exact value in tables/ (rounded the same way).", "",
            "| Report table | numbers | result |", "|---|---:|---|"]
    bad = 0
    for name, exp in expected_tex().items():
        toks = tex_tokens(tdir / name, not name.endswith("_s2_cloud.tex"))
        if len(toks) != len(exp):
            rep.append(f"| {name} | {len(toks)} vs {len(exp)} | MISMATCH: different number of values |")
            bad += 1
            continue
        diffs = [(i, t, v) for i, (t, v) in enumerate(zip(toks, exp)) if not same(t, v)]
        rep.append(f"| {name} | {len(toks)} | " + ("OK" if not diffs else "MISMATCH: " + "; ".join(
            f"#{i}: report {t}, table {v}" for i, t, v in diffs[:5])) + " |")
        bad += bool(diffs)
    return bad


def check_results_summary_text(rep):
    """Every quantitative statement of the text of Results_Summary.tex (data checks, results of both cities,
    comparison), recomputed from the tables. Statements are listed here as the report words them."""
    TA = lambda s: pd.read_csv(OUT / "accuracy" / f"{s}.csv", dtype={"lcz": str, "dropped": str})
    TD = lambda g, s: pd.read_csv(OUT / g / f"{s}.csv")
    A1 = {c: TA(f"A1_oa_macrof1_{c}").set_index(["config", "weighting", "metric"]).value for c in CITIES}
    A3 = {(c, key, w): TA(f"A3_{key}_{c}_{w}").set_index(["lcz", "config"]).value
          for c in CITIES for key in ("f1", "precision", "recall") for w in KINDS}
    A2 = {(c, m, w): TA(f"A2_diff_{m}_{c}_{w}").set_index(["row_config", "column_config"])
          for c in CITIES for m in ("oa", "macrof1") for w in KINDS}
    A5 = {c: TA(f"A5_drop_factor_{c}").set_index(["dropped", "weighting", "metric"]) for c in CITIES}
    MAT = [(m, w) for m in ("oa", "macrof1") for w in KINDS]              # the four difference matrices
    MK = [(m, w) for m in ("OA", "macro_F1") for w in KINDS]
    rows = []

    def add(sec, what, rs, comp, ok):
        rows.append(f"| {sec} | {what} | {rs} | {comp} | {'OK' if ok else 'MISMATCH'} |")

    def val(sec, what, rs, v):                     # one number, rounded as written
        d = len(rs.split(".")[1]) if "." in rs else 0
        c = f(v, d)
        add(sec, what, rs, c, c == rs.lstrip("+"))

    def span(sec, what, rs, vals):                 # 'a–b' = min–max, rounded as written
        lo = rs.split("–")[0]
        d = len(lo.split(".")[1]) if "." in lo else 0
        c = f"{f(min(vals), d)}–{f(max(vals), d)}"
        add(sec, what, rs, c, c == rs)

    def cap(sec, what, rs, vals):                  # '≤ x' = max
        d = len(rs.split(".")[1])
        add(sec, what, f"≤ {rs}", f(max(vals), d), f(max(vals), d) == rs)

    def best(c, w, m):
        return max(CONFIGS, key=lambda k: A1[c][(k, w, m)])

    def cls(c, key, w, l, k):
        return A3[(c, key, w)].loc[(l, k)]

    def winners(c, w, k):                         # classes where config k has the highest F1
        t = A3[(c, "f1", w)].unstack()
        return [l for l in t.index if t.loc[l].idxmax() == k]

    def d2(c, m, w, i, j):
        x = A2[(c, m, w)].loc[(i, j)]
        return x.diff_row_minus_column, bool(x.significant)

    def sigset(c, i, j):                          # matrices where row i - column j is significant
        return {(m, w) for m, w in MAT if d2(c, m, w, i, j)[1]}

    def d5(c, g, w, m):
        x = A5[c].loc[(g, w, m)]
        return x.drop_full_minus_reduced, bool(x.significant)

    def cond(sec, what, rs, comp, ok):
        add(sec, what, rs, comp, ok)

    def codes(c):
        return list(A3[(c, "f1", "pixel")].unstack().index)

    lname = {"oa": "OA", "macrof1": "macro-F1"}
    show = lambda s: ", ".join(f"{lname[m]} {w}" for m, w in sorted(s)) or "none"

    # ---- data sections
    s = "Data"
    d1 = {c: TD("data", f"D1_s2_screening_{c}") for c in CITIES}
    h, hc = d1["hanoi"], d1["hcmc"]
    val(s, "Hanoi same-day S2 cloud (%)", "0.001", h[h.days_from_prisma == 0].cloud_pct.iloc[0])
    val(s, "Hanoi S2 acquisitions within ±60 days", "31", len(h))
    cond(s, "Hanoi other usable dates", "2025-11-23, 2025-12-18, 2026-01-07", ", ".join(h[h.usable & ~h.used].date),
         ", ".join(h[h.usable & ~h.used].date) == "2025-11-23, 2025-12-18, 2026-01-07")
    val(s, "HCMC S2 acquisitions within ±60 days", "50", len(hc))
    cond(s, "HCMC: no usable acquisition within 40 days", "none", str(hc[hc.usable & (hc.days_from_prisma.abs() <= 40)].date.tolist()),
         not (hc.usable & (hc.days_from_prisma.abs() <= 40)).any())
    o118 = hc[hc.orbit.astype(str) == "118"].aoi_covered_pct
    span(s, "HCMC orbit 118: AOI covered (%)", "74–81", o118)
    f28 = hc[hc.date == "2025-02-28"].iloc[0]
    val(s, "HCMC 2025-02-28: cloud (%)", "0.15", f28.cloud_pct)
    val(s, "HCMC 2025-02-28: AOI missed (%)", "23", 100 - f28.aoi_covered_pct)
    u, o = hc[hc.used].iloc[0], hc[hc.usable & ~hc.used].iloc[0]
    for what, rs, x in (("cloud", 15, o.cloud_pct / u.cloud_pct), ("shadow", 70, o.shadow_pct / u.shadow_pct)):
        cond(s, f"HCMC 2025-02-05 vs 01-31: times more {what} (approximate, ± 10 %)", f"≈ {rs}", f"{x:.1f}", abs(x - rs) <= 0.1 * x)
    val(s, "HCMC 2025-02-05: cloud (%)", "3.75", o.cloud_pct)
    val(s, "HCMC 2025-02-05: shadow (%)", "3.40", o.shadow_pct)
    d3 = TD("data", "D3_s2_acquisitions_per_month").set_index(["city", "month"])
    for c, a, v, hf in (("hanoi", "86", "32", "11"), ("hcmc", "171", "126", "33")):
        y = d3.loc[(c, "Year")]
        x = f"{int(y.acquisitions)} / {int(y.with_valid_pixels)} / {int(y.ge50pct_aoi_valid)}"
        cond(s, f"{CITIES[c]}: S2 acquisitions / with valid pixels / ≥ 50 % valid", f"{a} / {v} / {hf}", x, x == f"{a} / {v} / {hf}")
    ce = sum(d3.loc[("hanoi", m), "clear_equivalent_days"] for m in ("Feb", "Mar", "Apr", "Jul", "Aug", "Sep", "Oct"))
    cond(s, "Hanoi Feb–Apr + Jul–Oct clear-equivalent days", "< 2", f"{ce:.2f}", ce < 2)
    hcm = [d3.loc[("hcmc", m), "clear_equivalent_days"] for m in MONTHS]
    cond(s, "HCMC: month with the fewest valid observations", "Sep", MONTHS[int(np.argmin(hcm))], MONTHS[int(np.argmin(hcm))] == "Sep")
    st = TD("data", "D2a_s2_per_pixel_stats").set_index("statistic")
    for c, ob, mo in (("hanoi", "14", "7"), ("hcmc", "39", "11")):
        cond(s, f"{CITIES[c]}: median valid observations / months", f"{ob} / {mo}",
             f"{st.loc['valid obs. median', c]:g} / {st.loc['valid months median', c]:g}",
             f"{st.loc['valid obs. median', c]:g} / {st.loc['valid months median', c]:g}" == f"{ob} / {mo}")
    for c, px in (("hanoi", "1007628"), ("hcmc", "1022375")):
        val(s, f"{CITIES[c]}: AOI pixels", px, st.loc["AOI pixels (30 m)", c])
    r1 = TD("reference", "R1_reference_per_class_hanoi").set_index("lcz")
    cond(s, "Hanoi original polygons used", "260 of 261", f"{r1.loc['All', 'polygons_original']} of 261",
         r1.loc["All", "polygons_original"] == 260)
    for c, n100, n500 in (("hanoi", "2", "20"), ("hcmc", "0", "19")):
        r3 = TD("reference", f"R3_fold_distance_{c}").set_index("lcz")
        cond(s, f"{CITIES[c]}: polygons < 100 m / < 500 m from a same-class polygon in another fold", f"{n100} / {n500}",
             f"{r3.loc['All', 'polygons_lt_100m']} / {r3.loc['All', 'polygons_lt_500m']}",
             f"{r3.loc['All', 'polygons_lt_100m']} / {r3.loc['All', 'polygons_lt_500m']}" == f"{n100} / {n500}")
    r3 = TD("reference", "R3_fold_distance_hanoi").set_index("lcz")
    cond(s, "Hanoi: < 100 m polygons are bare soil; < 500 m: 12 bare rock or paved", "F 2; E 12",
         f"F {r3.loc['F', 'polygons_lt_100m']}; E {r3.loc['E', 'polygons_lt_500m']}",
         r3.loc["F", "polygons_lt_100m"] == 2 and r3.loc["E", "polygons_lt_500m"] == 12)
    for c in CITIES:
        cond(s, f"{CITIES[c]}: no polygon touches a same-class polygon in another fold", "min > 0",
             f"min {TD('reference', f'R3_fold_distance_{c}').min_m.min()} m", TD("reference", f"R3_fold_distance_{c}").min_m.min() > 0)

    # ---- Hanoi
    s, c = "Hanoi", "hanoi"
    for w in KINDS:
        for m in ("OA", "macro_F1"):
            cond(s, f"best {METRICS[m]} ({w})", "Config 3", f"Config {best(c, w, m)}", best(c, w, m) == 3)
    val(s, "PRISMA macro-F1 pixel", "0.844", A1[c][(3, "pixel", "macro_F1")])
    val(s, "PRISMA macro-F1 polygon", "0.851", A1[c][(3, "polygon", "macro_F1")])
    for w, v in (("pixel", "0.813"), ("polygon", "0.820")):
        sec = sorted(CONFIGS, key=lambda k: -A1[c][(k, w, "macro_F1")])[1]
        cond(s, f"second macro-F1 ({w})", "Config 1", f"Config {sec}", sec == 1)
        val(s, f"S2 single date macro-F1 {w}", v, A1[c][(1, w, "macro_F1")])
    o = sorted((5, 4, 2), key=lambda k: -A1[c][(k, "pixel", "macro_F1")])
    cond(s, "order after the single date (macro-F1 pixel)", "5, 4, 2", ", ".join(map(str, o)), o == [5, 4, 2])
    span(s, "macro-F1 of TESSERA, AlphaEarth, composite", "0.763–0.794", [A1[c][(k, w, "macro_F1")] for k in (2, 4, 5) for w in KINDS])
    val(s, "UCPs macro-F1 pixel", "0.635", A1[c][(0, "pixel", "macro_F1")])
    val(s, "UCPs macro-F1 polygon", "0.647", A1[c][(0, "polygon", "macro_F1")])
    allsig = all(d2(c, m, w, k, 0)[1] and d2(c, m, w, k, 0)[0] > 0 for k in range(1, 6) for m, w in MAT)
    cond(s, "every config significantly better than UCPs", "yes", str(allsig), allsig)
    span(s, "gain over UCPs, OA", "0.11–0.18", [d2(c, "oa", w, k, 0)[0] for k in range(1, 6) for w in KINDS])
    span(s, "gain over UCPs, macro-F1", "0.12–0.21", [d2(c, "macrof1", w, k, 0)[0] for k in range(1, 6) for w in KINDS])
    ok = all(d2(c, m, w, 3, j)[1] and d2(c, m, w, 3, j)[0] > 0 for j in (0, 1, 2, 4, 5) for m, w in MAT)
    cond(s, "PRISMA significantly better than all others, four matrices", "yes", str(ok), ok)
    val(s, "PRISMA − S2 single, macro-F1 pixel", "+0.031", d2(c, "macrof1", "pixel", 3, 1)[0])
    val(s, "PRISMA − composite, macro-F1 pixel", "+0.081", d2(c, "macrof1", "pixel", 3, 2)[0])
    cond(s, "single date > composite, four matrices", "all four", show(sigset(c, 1, 2)), len(sigset(c, 1, 2)) == 4)
    val(s, "single − composite, macro-F1 pixel", "+0.050", d2(c, "macrof1", "pixel", 1, 2)[0])
    val(s, "single − composite, macro-F1 polygon", "+0.049", d2(c, "macrof1", "polygon", 1, 2)[0])
    ns = [(i, j) for i, j in ((4, 5), (1, 4), (1, 5)) if sigset(c, i, j)]
    cond(s, "embeddings do not differ from each other or the single date", "no significant pair", str(ns) if ns else "none", not ns)
    cond(s, "AlphaEarth vs composite", "not significant", show(sigset(c, 4, 2)), not sigset(c, 4, 2))
    cond(s, "TESSERA > composite only in", "macro-F1 pixel, OA polygon", show(sigset(c, 5, 2)),
         sigset(c, 5, 2) == {("macrof1", "pixel"), ("oa", "polygon")})
    val(s, "TESSERA − composite, macro-F1 pixel", "+0.031", d2(c, "macrof1", "pixel", 5, 2)[0])
    val(s, "TESSERA − composite, OA polygon", "+0.020", d2(c, "oa", "polygon", 5, 2)[0])
    wn = winners(c, "pixel", 3)
    cond(s, "PRISMA best pixel F1 for", "3, 4, 5, 8, F", ", ".join(wn), wn == ["3", "4", "5", "8", "F"])
    val(s, "D F1 pixel, PRISMA", "0.740", cls(c, "f1", "pixel", "D", 3))
    val(s, "D F1 pixel, single date", "0.744", cls(c, "f1", "pixel", "D", 1))
    span(s, "D F1 pixel, configs 2, 4, 5", "0.43–0.54", [cls(c, "f1", "pixel", "D", k) for k in (2, 4, 5)])
    val(s, "F F1 pixel, PRISMA", "0.91", cls(c, "f1", "pixel", "F", 3))
    val(s, "F F1 pixel, single date", "0.88", cls(c, "f1", "pixel", "F", 1))
    span(s, "F F1 pixel, configs 2, 4, 5", "0.69–0.76", [cls(c, "f1", "pixel", "F", k) for k in (2, 4, 5)])
    t = A3[(c, "f1", "pixel")].unstack()[3]
    cond(s, "weakest class for PRISMA (pixel)", "5", t.idxmin(), t.idxmin() == "5")
    val(s, "F1 pixel 5, PRISMA", "0.72", t.min())
    val(s, "D composite precision pixel", "0.50", cls(c, "precision", "pixel", "D", 2))
    val(s, "D composite recall pixel", "0.39", cls(c, "recall", "pixel", "D", 2))
    span(s, "F recall pixel, configs 2, 4, 5", "0.76–0.81", [cls(c, "recall", "pixel", "F", k) for k in (2, 4, 5)])
    span(s, "F precision pixel, configs 2, 4, 5", "0.64–0.71", [cls(c, "precision", "pixel", "F", k) for k in (2, 4, 5)])
    span(s, "E precision pixel, all configs", "0.54–0.77", [cls(c, "precision", "pixel", "E", k) for k in CONFIGS])
    span(s, "E recall pixel, all configs", "0.88–0.93", [cls(c, "recall", "pixel", "E", k) for k in CONFIGS])
    ok = all(cls(c, "precision", "pixel", "8", k) > cls(c, "recall", "pixel", "8", k) for k in CONFIGS)
    cond(s, "8: precision > recall in every config (pixel)", "yes", str(ok), ok)
    wn = winners(c, "polygon", 3)
    cond(s, "PRISMA best polygon F1 for", "3, 4, 5, 8, F (+ tie on 6)", ", ".join(wn), set(wn) - {"6"} == {"3", "4", "5", "8", "F"})
    cond(s, "6 polygon F1: PRISMA vs AlphaEarth (tie)", "0.77 / 0.77",
         f"{f(cls(c, 'f1', 'polygon', '6', 3), 2)} / {f(cls(c, 'f1', 'polygon', '6', 4), 2)}",
         f(cls(c, "f1", "polygon", "6", 3), 2) == f(cls(c, "f1", "polygon", "6", 4), 2) == "0.77")
    span(s, "D F1 polygon, PRISMA and single", "0.72–0.75", [cls(c, "f1", "polygon", "D", k) for k in (1, 3)])
    span(s, "D F1 polygon, configs 2, 4, 5", "0.48–0.54", [cls(c, "f1", "polygon", "D", k) for k in (2, 4, 5)])
    span(s, "F F1 polygon, PRISMA and single", "0.85–0.92", [cls(c, "f1", "polygon", "F", k) for k in (1, 3)])
    span(s, "F F1 polygon, configs 2, 4, 5", "0.65–0.70", [cls(c, "f1", "polygon", "F", k) for k in (2, 4, 5)])
    span(s, "E F1 polygon, all configs", "0.91–0.96", [cls(c, "f1", "polygon", "E", k) for k in CONFIGS])
    span(s, "E precision polygon, all configs", "0.93–0.98", [cls(c, "precision", "polygon", "E", k) for k in CONFIGS])
    val(s, "8 F1 PRISMA polygon", "0.82", cls(c, "f1", "polygon", "8", 3))
    val(s, "8 F1 PRISMA pixel", "0.91", cls(c, "f1", "pixel", "8", 3))
    ok = all(cls(c, "precision", "polygon", "8", k) < cls(c, "recall", "polygon", "8", k) for k in CONFIGS)
    cond(s, "8: precision < recall in every config (polygon)", "yes", str(ok), ok)
    cond(s, "8 PRISMA polygon precision / recall", "0.77 / 0.89",
         f"{f(cls(c, 'precision', 'polygon', '8', 3), 2)} / {f(cls(c, 'recall', 'polygon', '8', 3), 2)}",
         f"{f(cls(c, 'precision', 'polygon', '8', 3), 2)} / {f(cls(c, 'recall', 'polygon', '8', 3), 2)}" == "0.77 / 0.89")
    top = max(GROUPS, key=lambda g: d5(c, g, "pixel", "macro_F1")[0])
    cond(s, "largest drop (macro-F1 pixel)", "UCP", top, top == "UCP")
    val(s, "UCP drop, macro-F1 pixel", "0.069", d5(c, "UCP", "pixel", "macro_F1")[0])
    top = max(GROUPS[:4], key=lambda g: d5(c, g, "pixel", "macro_F1")[0])
    cond(s, "most useful PRISMA region", "VIS", top, top == "VIS")
    val(s, "VIS drop, macro-F1 pixel", "0.032", d5(c, "VIS", "pixel", "macro_F1")[0])
    val(s, "VIS drop, macro-F1 polygon", "0.028", d5(c, "VIS", "polygon", "macro_F1")[0])
    for g in ("NIR", "SWIR1"):
        sg = {(m, w) for m, w in MK if d5(c, g, w, m)[1]}
        cond(s, f"{g} drop", "not significant", str(sorted(sg)) if sg else "none", not sg)
    for g, exp in (("SWIR2", {("OA", "pixel"), ("macro_F1", "polygon")}), ("S1", {("OA", "polygon")})):
        sg = {(m, w) for m, w in MK if d5(c, g, w, m)[1]}
        cond(s, f"{g} drop significant only in", ", ".join(f"{m} {w}" for m, w in sorted(exp)),
             ", ".join(f"{m} {w}" for m, w in sorted(sg)) or "none", sg == exp)
    val(s, "SWIR2 drop, OA pixel", "0.002", d5(c, "SWIR2", "pixel", "OA")[0])
    val(s, "SWIR2 drop, macro-F1 polygon", "0.003", d5(c, "SWIR2", "polygon", "macro_F1")[0])
    val(s, "S1 drop, OA polygon", "0.012", d5(c, "S1", "polygon", "OA")[0])

    # ---- HCMC
    s, c = "HCMC", "hcmc"
    for w in KINDS:
        for m in ("OA", "macro_F1"):
            cond(s, f"best {METRICS[m]} ({w})", "Config 4", f"Config {best(c, w, m)}", best(c, w, m) == 4)
    for k, vp, vq in ((4, "0.665", "0.667"), (3, "0.635", "0.632"), (5, "0.628", "0.636"), (2, "0.607", "0.613"),
                      (1, "0.581", "0.589"), (0, "0.472", "0.470")):
        val(s, f"{SHORT[k]} macro-F1 pixel", vp, A1[c][(k, "pixel", "macro_F1")])
        val(s, f"{SHORT[k]} macro-F1 polygon", vq, A1[c][(k, "polygon", "macro_F1")])
    gap = {k: A1["hanoi"][(k, "pixel", "macro_F1")] - A1[c][(k, "pixel", "macro_F1")] for k in CONFIGS}
    cond(s, "Hanoi − HCMC macro-F1 pixel: smallest / largest", "0.12 (AlphaEarth) / 0.23 (S2 single)",
         f"{f(min(gap.values()), 2)} ({SHORT[min(gap, key=gap.get)]}) / {f(max(gap.values()), 2)} ({SHORT[max(gap, key=gap.get)]})",
         (min(gap, key=gap.get), max(gap, key=gap.get), f(min(gap.values()), 2), f(max(gap.values()), 2)) == (4, 1, "0.12", "0.23"))
    span(s, "Hanoi − HCMC OA pixel", "0.13–0.22", [A1["hanoi"][(k, "pixel", "OA")] - A1[c][(k, "pixel", "OA")] for k in CONFIGS])
    cond(s, "every config less accurate than in Hanoi (pixel OA, macro-F1)", "yes", "",
         all(A1["hanoi"][(k, "pixel", m)] > A1[c][(k, "pixel", m)] for k in CONFIGS for m in ("OA", "macro_F1")))
    val(s, "HCMC classes", "14", len(codes(c)))
    allsig = all(d2(c, m, w, k, 0)[1] and d2(c, m, w, k, 0)[0] > 0 for k in range(1, 6) for m, w in MAT)
    cond(s, "every config significantly better than UCPs", "yes", str(allsig), allsig)
    for j in (1, 2):
        cond(s, f"AlphaEarth > config {j}, four matrices", "all four", show(sigset(c, 4, j)), len(sigset(c, 4, j)) == 4)
    cond(s, "AlphaEarth > PRISMA only in", "OA polygon, macro-F1 polygon", show(sigset(c, 4, 3)),
         sigset(c, 4, 3) == {("oa", "polygon"), ("macrof1", "polygon")})
    val(s, "AlphaEarth − PRISMA, OA polygon", "+0.034", d2(c, "oa", "polygon", 4, 3)[0])
    val(s, "AlphaEarth − PRISMA, macro-F1 polygon", "+0.035", d2(c, "macrof1", "polygon", 4, 3)[0])
    cond(s, "AlphaEarth > TESSERA in all but macro-F1 polygon", "OA pixel, OA polygon, macro-F1 pixel", show(sigset(c, 4, 5)),
         sigset(c, 4, 5) == {("oa", "pixel"), ("oa", "polygon"), ("macrof1", "pixel")})
    cond(s, "PRISMA vs TESSERA", "not significant", show(sigset(c, 3, 5)), not sigset(c, 3, 5))
    for k, v in ((3, "+0.028"), (5, "+0.020")):
        cond(s, f"{SHORT[k]} > composite only in", "macro-F1 pixel", show(sigset(c, k, 2)), sigset(c, k, 2) == {("macrof1", "pixel")})
        val(s, f"{SHORT[k]} − composite, macro-F1 pixel", v, d2(c, "macrof1", "pixel", k, 2)[0])
    below = {(j, m, w) for j in (2, 3, 4, 5) for m, w in MAT if not (d2(c, m, w, 1, j)[1] and d2(c, m, w, 1, j)[0] < 0)}
    cond(s, "S2 single below configs 2–5 except composite in macro-F1 polygon", "(2, macro-F1 polygon)",
         ", ".join(f"({j}, {lname[m]} {w})" for j, m, w in sorted(below)) or "none", below == {(2, "macrof1", "polygon")})
    wn = winners(c, "pixel", 4)
    val(s, "classes where AlphaEarth has the best pixel F1", "9", len(wn))
    for l, k in (("D", 3), ("F", 3), ("5", 5), ("E", 5), ("2", 2)):
        t = A3[(c, "f1", "pixel")].unstack().loc[l]
        cond(s, f"best pixel F1 for {l}", SHORT[k], SHORT[t.idxmax()], t.idxmax() == k)
    val(s, "D F1 pixel, PRISMA", "0.77", cls(c, "f1", "pixel", "D", 3))
    val(s, "F F1 pixel, PRISMA", "0.72", cls(c, "f1", "pixel", "F", 3))
    for l, v in (("4", "0.31"), ("9", "0.43"), ("5", "0.49"), ("1", "0.50")):
        cap(s, f"F1 pixel {l}, max over configs", v, [cls(c, "f1", "pixel", l, k) for k in CONFIGS])
    span(s, "4 recall pixel, all configs", "0.18–0.28", [cls(c, "recall", "pixel", "4", k) for k in CONFIGS])
    ok = all(cls(c, "recall", "pixel", "4", k) < cls(c, "precision", "pixel", "4", k) for k in CONFIGS)
    cond(s, "4: recall < precision in every config", "yes", str(ok), ok)
    span(s, "1 precision pixel, all configs", "0.34–0.40", [cls(c, "precision", "pixel", "1", k) for k in CONFIGS])
    span(s, "1 recall pixel, all configs", "0.46–0.67", [cls(c, "recall", "pixel", "1", k) for k in CONFIGS])
    cap(s, "9 precision and recall pixel, max", "0.46", [cls(c, key, "pixel", "9", k) for key in ("precision", "recall") for k in CONFIGS])
    for k, v in ((3, "0.77 / 0.77"), (4, "0.74 / 0.70")):
        x = f"{f(cls(c, 'precision', 'pixel', 'D', k), 2)} / {f(cls(c, 'recall', 'pixel', 'D', k), 2)}"
        cond(s, f"D precision / recall pixel, {SHORT[k]}", v, x, x == v)
    span(s, "F precision pixel, all configs", "0.46–0.66", [cls(c, "precision", "pixel", "F", k) for k in CONFIGS])
    span(s, "F recall pixel, all configs", "0.55–0.80", [cls(c, "recall", "pixel", "F", k) for k in CONFIGS])
    ok = all(cls(c, "precision", "pixel", "F", k) < cls(c, "recall", "pixel", "F", k) for k in CONFIGS)
    cond(s, "F: precision < recall in every config", "yes", str(ok), ok)
    span(s, "E precision pixel, embeddings", "0.81–0.85", [cls(c, "precision", "pixel", "E", k) for k in (4, 5)])
    t = A3[(c, "precision", "pixel")].unstack().loc["E"]
    cond(s, "E: embeddings have the highest precision", "4, 5", ", ".join(map(str, t.nlargest(2).index)), set(t.nlargest(2).index) == {4, 5})
    span(s, "E recall pixel, configs 1–5", "0.59–0.69", [cls(c, "recall", "pixel", "E", k) for k in range(1, 6)])
    val(s, "classes where AlphaEarth has the best polygon F1", "7", len(winners(c, "polygon", 4)))
    for l, k in (("D", 3), ("F", 3), ("G", 3), ("5", 5), ("6", 5), ("E", 5), ("2", 2)):
        t = A3[(c, "f1", "polygon")].unstack().loc[l]
        cond(s, f"best polygon F1 for {l}", SHORT[k], SHORT[t.idxmax()], t.idxmax() == k)
    val(s, "D F1 polygon, PRISMA", "0.76", cls(c, "f1", "polygon", "D", 3))
    val(s, "D F1 polygon, AlphaEarth", "0.73", cls(c, "f1", "polygon", "D", 4))
    val(s, "F F1 polygon, PRISMA", "0.80", cls(c, "f1", "polygon", "F", 3))
    val(s, "E F1 polygon, TESSERA", "0.78", cls(c, "f1", "polygon", "E", 5))
    for l, v in (("4", "0.33"), ("9", "0.46"), ("5", "0.48")):
        cap(s, f"F1 polygon {l}, max over configs", v, [cls(c, "f1", "polygon", l, k) for k in CONFIGS])
    x = f"{f(cls(c, 'precision', 'polygon', 'F', 3), 2)} / {f(cls(c, 'recall', 'polygon', 'F', 3), 2)}"
    cond(s, "F precision / recall polygon, PRISMA", "0.79 / 0.82", x, x == "0.79 / 0.82")
    span(s, "1 precision polygon, all configs", "0.47–0.51", [cls(c, "precision", "polygon", "1", k) for k in CONFIGS])
    span(s, "1 recall polygon, all configs", "0.43–0.63", [cls(c, "recall", "polygon", "1", k) for k in CONFIGS])
    top = max(GROUPS, key=lambda g: d5(c, g, "pixel", "macro_F1")[0])
    cond(s, "largest drop (macro-F1 pixel)", "UCP", top, top == "UCP")
    val(s, "UCP drop, macro-F1 pixel", "0.047", d5(c, "UCP", "pixel", "macro_F1")[0])
    val(s, "UCP drop, macro-F1 polygon", "0.040", d5(c, "UCP", "polygon", "macro_F1")[0])
    sg = {(m, w) for m, w in MK if d5(c, "S1", w, m)[1]}
    cond(s, "S1 drop significant in all four", "all four", ", ".join(f"{m} {w}" for m, w in sorted(sg)), len(sg) == 4)
    for m, w, v in (("macro_F1", "pixel", "0.013"), ("macro_F1", "polygon", "0.013"), ("OA", "pixel", "0.011"), ("OA", "polygon", "0.012")):
        val(s, f"S1 drop, {METRICS[m]} {w}", v, d5(c, "S1", w, m)[0])
    sig = [g for g in GROUPS[:4] if any(d5(c, g, w, "macro_F1")[1] for w in KINDS)]
    cond(s, "PRISMA regions with a significant macro-F1 drop", "VIS", ", ".join(sig) or "none", sig == ["VIS"])
    val(s, "VIS drop, macro-F1 pixel", "0.010", d5(c, "VIS", "pixel", "macro_F1")[0])
    val(s, "VIS drop, macro-F1 polygon", "0.007", d5(c, "VIS", "polygon", "macro_F1")[0])
    top = max(GROUPS[:4], key=lambda g: d5(c, g, "pixel", "macro_F1")[0])
    cond(s, "largest PRISMA drop", "SWIR1", top, top == "SWIR1")
    val(s, "SWIR1 drop, macro-F1 pixel", "0.013", d5(c, "SWIR1", "pixel", "macro_F1")[0])
    val(s, "SWIR1 drop, macro-F1 polygon", "0.012", d5(c, "SWIR1", "polygon", "macro_F1")[0])
    sg = {(m, w) for m, w in MK if d5(c, "SWIR1", w, "macro_F1")[1] and m == "macro_F1"}
    cond(s, "SWIR1 macro-F1 drop CIs include 0", "yes", "significant: " + (", ".join(w for _, w in sg) or "none"), not sg)
    for g in ("NIR", "SWIR2"):
        sg = {(m, w) for m, w in MK if d5(c, g, w, m)[1]}
        cond(s, f"{g} drop", "not significant", str(sorted(sg)) if sg else "none", not sg)

    # ---- comparison
    s = "Comparison"
    gains = [d2("hanoi", "macrof1", w, 3, j)[0] for j in (1, 2, 4, 5) for w in KINDS]
    ok = all(d2("hanoi", "macrof1", w, 3, j)[1] for j in (1, 2, 4, 5) for w in KINDS)
    span(s, "Hanoi PRISMA − configs 1, 2, 4, 5, macro-F1", "0.03–0.08", gains)
    cond(s, "Hanoi PRISMA significantly better than 1, 2, 4, 5 (macro-F1)", "yes", str(ok), ok)
    val(s, "HCMC composite − PRISMA, macro-F1 pixel", "-0.028", d2("hcmc", "macrof1", "pixel", 2, 3)[0])
    val(s, "UCPs macro-F1, Hanoi (pixel)", "0.63", A1["hanoi"][(0, "pixel", "macro_F1")])
    val(s, "UCPs macro-F1, HCMC (pixel)", "0.47", A1["hcmc"][(0, "pixel", "macro_F1")])
    cond(s, "UCP removal is the largest drop in both cities", "yes", "",
         all(max(GROUPS, key=lambda g: d5(cc, g, w, "macro_F1")[0]) == "UCP" for cc in CITIES for w in KINDS))
    span(s, "configs 1–5 − UCPs, macro-F1, both cities", "0.11–0.21",
         [d2(cc, "macrof1", w, k, 0)[0] for cc in CITIES for k in range(1, 6) for w in KINDS])
    for cc in CITIES:
        for w in KINDS:
            t = A3[(cc, "f1", w)].unstack().loc["F"]
            cond(s, f"best F1 for bare soil, {CITIES[cc]} {w}", "PRISMA", SHORT[t.idxmax()], t.idxmax() == 3)
    x = " / ".join(f(cls("hcmc", "f1", w, "D", 3), 3) for w in KINDS) + " vs " + " / ".join(f(cls("hcmc", "f1", w, "D", 4), 3) for w in KINDS)
    cond(s, "HCMC D F1 PRISMA vs AlphaEarth (pixel / polygon)", "0.772 / 0.759 vs 0.720 / 0.734", x, x == "0.772 / 0.759 vs 0.720 / 0.734")
    x = f"{f(cls('hanoi', 'f1', 'pixel', 'D', 1), 3)} vs {f(cls('hanoi', 'f1', 'pixel', 'D', 3), 3)}; " \
        f"{f(cls('hanoi', 'f1', 'polygon', 'D', 1), 3)} vs {f(cls('hanoi', 'f1', 'polygon', 'D', 3), 3)}"
    cond(s, "Hanoi D F1 single vs PRISMA (pixel; polygon)", "0.744 vs 0.740; 0.746 vs 0.720", x, x == "0.744 vs 0.740; 0.746 vs 0.720")
    t = A3[("hcmc", "f1", "polygon")].unstack()
    over = [l for l in ("1", "4", "5", "9") if t.loc[l].max() > 0.5]
    cond(s, "HCMC polygon F1 > 0.50 among 1, 4, 5, 9", "only 1", ", ".join(over), over == ["1"])
    val(s, "HCMC compact high-rise polygon F1, AlphaEarth", "0.56", cls("hcmc", "f1", "polygon", "1", 4))
    cond(s, "HCMC compact high-rise polygon F1: best config", "AlphaEarth", SHORT[t.loc["1"].idxmax()], t.loc["1"].idxmax() == 4)
    pxw = A3[("hcmc", "f1", "pixel")].unstack()
    under = [l for l in ("1", "4", "5", "9") if pxw.loc[l].max() >= 0.5 + 0.005]
    cond(s, "HCMC 1, 4, 5, 9 below pixel F1 0.50 whatever the input", "all ≤ 0.50", ", ".join(f"{l} {f(pxw.loc[l].max(), 2)}" for l in ("1", "4", "5", "9")), not under)

    rep += ["", "## 2. Results_Summary text", "",
            "Each quantitative statement of the text of `Results_Summary.tex` (data checks, results for Hanoi and HCMC, "
            "comparison), recomputed from the tables and rounded as the report writes it.", "",
            "| Part | Statement | Report | Tables | Result |", "|---|---|---|---|---|"] + rows
    return sum("| MISMATCH |" in r for r in rows), len(rows)


def check_manuscript(rep):
    """Numbers quoted in chapters 3-4 of the manuscript vs the tables (or their source, marked 'no table')."""
    T = lambda g, s: pd.read_csv(OUT / g / f"{s}.csv")
    rows = []

    def claim(sec, what, ms, val, table, d=None, status=None):
        if status is None:
            if isinstance(val, str) or isinstance(ms, str) and not re.fullmatch(r"[-\d.,]+", ms):
                ok = str(ms) == str(val)
            else:
                dd = d if d is not None else (len(str(ms).split(".")[1]) if "." in str(ms) else 0)
                ok = abs(float(str(ms).replace(",", "")) - float(val)) <= 0.5 * 10 ** -dd + 1e-9
            status = "OK" if ok else "MISMATCH"
        shown = val if isinstance(val, str) else (f"{val:.4g}" if isinstance(val, float) else str(val))
        rows.append(f"| {sec} | {what} | {ms} | {shown} | {table} | {status} |")

    st = T("data", "D2a_s2_per_pixel_stats").set_index("statistic")
    for c, km in (("hanoi", "907"), ("hcmc", "920")):
        claim("3.1", f"AOI area, {CITIES[c]} (km²)", km, st.loc["AOI (km²)", c], "D2a")

    s = {c: T("data", f"D1_s2_screening_{c}") for c in CITIES}
    h0 = s["hanoi"][s["hanoi"].days_from_prisma == 0].iloc[0]
    claim("3.2", "Hanoi same-day S2: AOI covered (%)", "100", h0.aoi_covered_pct, "D1", d=2)
    claim("3.2", "Hanoi same-day S2: cloud (%)", "0.00", h0.cloud_pct, "D1")
    claim("3.2", "Hanoi same-day S2: cloud shadow (%)", "0.00", h0.shadow_pct, "D1")
    hc = s["hcmc"]
    u = hc[hc.used].iloc[0]
    claim("3.2", "HCMC S2 single date", "2025-01-31", u.date, "D1")
    claim("3.2", "HCMC S2 single date: days before PRISMA", "47", -u.days_from_prisma, "D1")
    full = hc[hc.aoi_covered_pct > 95]
    claim("3.2", "HCMC: clearest image covering the AOI within 60 days", "2025-01-31", full.loc[full.cloud_pct.idxmin(), "date"], "D1")
    claim("3.2", "HCMC 2025-01-31: cloud (%)", "0.25", u.cloud_pct, "D1")
    claim("3.2", "HCMC 2025-01-31: cloud shadow (%)", "0.05", u.shadow_pct, "D1")
    oth = hc[hc.usable & ~hc.used]
    claim("3.2", "HCMC: only other usable image (whole AOI, < 5 % cloud)", "2025-02-05",
          oth.date.iloc[0] if len(oth) == 1 else f"{len(oth)} others: {', '.join(oth.date)}", "D1")
    if len(oth) == 1:
        o = oth.iloc[0]
        claim("3.2", "HCMC 2025-02-05: days closer to PRISMA", "5", o.days_from_prisma - u.days_from_prisma, "D1")
        claim("3.2", "HCMC 2025-02-05: cloud (%)", "3.7", o.cloud_pct, "D1")
        claim("3.2", "HCMC 2025-02-05: cloud shadow (%)", "3.4", o.shadow_pct, "D1")
    d3 = T("data", "D3_s2_acquisitions_per_month")
    for c, n in (("hanoi", "86"), ("hcmc", "171")):
        claim("3.2", f"S2 acquisitions 2025, {CITIES[c]}", n, d3[(d3.city == c) & (d3.month == "Year")].acquisitions.iloc[0], "D3")
    dist = T("data", "D2b_s2_per_pixel_distribution")
    ob, mo = dist[dist.variable == "valid observations"].set_index("class"), dist[dist.variable == "valid months"].set_index("class")
    claim("3.2", "Hanoi: pixels with 10–19 valid observations (%)", "97.6", ob.loc["10–19", "hanoi_pct_of_aoi"], "D2b")
    claim("3.2", "HCMC: pixels with ≥ 20 valid observations (%)", "89.9", ob.loc[["20–39", "≥ 40"], "hcmc_pct_of_aoi"].sum(), "D2b")
    claim("3.2", "Hanoi: pixels with < 5 observations (% of AOI)", "0.003", st.loc["< 5 valid obs. (%)", "hanoi"], "D2a")
    claim("3.2", "HCMC: pixels with < 5 observations", "0", st.loc["< 5 valid obs. (pixels)", "hcmc"], "D2a")
    claim("3.2", "Hanoi: pixels with valid data in 5–8 months (%)", "97.2", mo.loc[["5", "6", "7", "8"], "hanoi_pct_of_aoi"].sum(), "D2b")
    claim("3.2", "HCMC: pixels with valid data in 11 or 12 months (%)", "87.5", mo.loc[["11", "12"], "hcmc_pct_of_aoi"].sum(), "D2b")
    hm = d3[d3.city == "hanoi"].set_index("month")
    claim("3.2", "Hanoi: January + November share of all valid observations (%)", "53",
          hm.loc[["Jan", "Nov"], "share_of_valid_obs_pct"].sum(), "D3")
    d7 = T("data", "D7_s2_valid_share_per_month").set_index("month")
    for mth in ("Feb", "Mar", "Jul"):
        x = d7.loc[mth, "hanoi_valid_pct_of_aoi"]
        claim("3.2", f"Hanoi {mth}: AOI share with any valid observation (%)", "< 5", f"{x:.2f}", "D7",
              status="OK" if x < 5 else "MISMATCH")
    claim("3.2", "Hanoi: months with < 5 % of the AOI valid", "Feb, Mar, Jul",
          ", ".join(d7.index[d7.hanoi_valid_pct_of_aoi < 5]), "D7")
    claim("3.2", "HCMC Sep: AOI share with any valid observation (%)", "56", d7.loc["Sep", "hcmc_valid_pct_of_aoi"], "D7")
    rest = d7.drop("Sep").hcmc_valid_pct_of_aoi
    claim("3.2", "HCMC other months: AOI share with any valid observation, minimum (%)", "≥ 87",
          f"{rest.min():.2f} ({rest.idxmin()})", "D7", status="OK" if rest.min() >= 87 else "MISMATCH")
    claim("3.2", "Hanoi: pixels with valid data in ≤ 3 months (%)", "0.06", st.loc["≤ 3 valid months (%)", "hanoi"], "D2a")
    claim("3.2", "HCMC: pixels with valid data in ≤ 3 months", "0", st.loc["≤ 3 valid months (pixels)", "hcmc"], "D2a")

    d4 = T("data", "D4_s1_acquisitions_per_month").set_index("month")
    for c, n in (("hanoi", "27"), ("hcmc", "30")):
        claim("3.2", f"S1 acquisitions, {CITIES[c]}", n, d4.loc["Year", c], "D4")
        obs = re.search(r"Observations per pixel in the AOI \(one image per acquisition\): (.+)",
                        md_section(ANA / "s1_acquisitions" / "s1_per_month.md", CITIES[c])).group(1)
        claim("3.2", f"S1: every pixel observed in each acquisition, {CITIES[c]}", f"{n}: 100.00 %", obs.strip(),
              "no table (a3 s1_per_month.md)")
    hm1 = d4.loc[MONTHS, "hcmc"].astype(int)
    claim("3.2", "S1 HCMC: acquisitions per month", "2–3", f"{hm1.min()}–{hm1.max()}", "D4")
    hn = d4.loc[MONTHS, "hanoi"].astype(int)
    claim("3.2", "S1 Hanoi: May / June", "1 / 0", f"{hn['May']} / {hn['Jun']}", "D4")
    rest = hn.drop(["May", "Jun"])
    claim("3.2", "S1 Hanoi: other months", "2–3", f"{rest.min()}–{rest.max()}", "D4")

    for c, npol, ncl in (("hanoi", "268", "10"), ("hcmc", "207", "14")):
        r = T("reference", f"R1_reference_per_class_{c}")
        cl, al = r[r.lcz != "All"], r[r.lcz == "All"].iloc[0]
        claim("3.3", f"Polygons, {CITIES[c]}", npol, al.polygons, "R1")
        claim("3.3", f"Classes, {CITIES[c]}", ncl, len(cl), "R1")
        srt = cl.sort_values("polygons")
        lo, hi = srt.iloc[0], srt.iloc[-1]
        claim("3.3", f"{CITIES[c]}: fewest polygons", {"hanoi": "13 (LCZ 4)", "hcmc": "10 (LCZ E)"}[c],
              f"{lo.polygons} (LCZ {lo.lcz})" + (" — tie" if (cl.polygons == lo.polygons).sum() > 1 else ""), "R1")
        claim("3.3", f"{CITIES[c]}: most polygons", {"hanoi": "64 (LCZ E)", "hcmc": "36 (LCZ 3)"}[c],
              f"{hi.polygons} (LCZ {hi.lcz})", "R1")
        if c == "hanoi":
            claim("3.3", "Hanoi: second most polygons", "60 (LCZ 3)", f"{srt.iloc[-2].polygons} (LCZ {srt.iloc[-2].lcz})", "R1")
        claim("3.3", f"Valid pixels, {CITIES[c]}", {"hanoi": "29,046", "hcmc": "43,110"}[c], al.valid_pixels, "R1")
        big = cl.loc[cl.valid_pixels.idxmax()]
        claim("3.3", f"{CITIES[c]}: class with most pixels", {"hanoi": "G: 7,350", "hcmc": "G: 6,493"}[c],
              f"{big.lcz}: {big.valid_pixels:,}", "R1")

    r4a, r4b = T("reference", "R4a_hcmc_ndvi_per_class").set_index("lcz_label"), T("reference", "R4b_hcmc_ndvi_changed_polygons")
    claim("3.3", "HCMC LCZ F: polygons", "12", r4a.loc["F Bare soil or sand", "polygons"], "R4a")
    claim("3.3", "HCMC LCZ F: green on 2025-01-31, bare on PRISMA date", "6", r4a.loc["F Bare soil or sand", "n_changed_down"], "R4a")
    fch = r4b[r4b.lcz_label == "F Bare soil or sand"]
    claim("3.3", "HCMC changed F polygons: NDVI on 2025-01-31", "0.80–0.88",
          f"{f(fch.s2_0131_ndvi.min(), 2)}–{f(fch.s2_0131_ndvi.max(), 2)} ({fch.s2_0131_ndvi.min():.3f}–{fch.s2_0131_ndvi.max():.3f})", "R4b",
          status="OK" if (f(fch.s2_0131_ndvi.min(), 2), f(fch.s2_0131_ndvi.max(), 2)) == ("0.80", "0.88") else "MISMATCH")
    p_lo, p_hi = fch.prisma_0319_ndvi.min(), fch.prisma_0319_ndvi.max()
    claim("3.3", "HCMC changed F polygons: NDVI on PRISMA date", "0.37–0.48",
          f"{f(p_lo, 2)}–{f(p_hi, 2)} (exact {p_lo:.4f}–{p_hi:.4f})", "R4b",
          status="OK" if (f(p_lo, 2), f(p_hi, 2)) == ("0.37", "0.48") else "MISMATCH")
    other = r4a.drop("F Bare soil or sand")
    other = other[other["n_changed_abs_adj_gt_0.20"] > 0]
    claim("3.3", "HCMC: no land-cover change in the other classes", "none",
          "; ".join(f"{i}: {int(r['n_changed_abs_adj_gt_0.20'])} polygons |adj| > 0.20 ({int(r.n_changed_down)} down)"
                    for i, r in other.iterrows()) or "none", "R4a",
          status="OK" if other.empty else "CHECK WORDING")

    for c, km in (("hanoi", "1.9"), ("hcmc", "2.1")):
        r3 = T("reference", f"R3_fold_distance_{c}").set_index("lcz")
        claim("4.1", f"Median distance to nearest same-class polygon in another fold, {CITIES[c]} (km)", km,
              r3.loc["All", "median_m"] / 1000, "R3")
        claim("4.1", f"Polygons closer than 500 m, {CITIES[c]} (%)", "< 10", f"{r3.loc['All', 'pct_lt_500m']:.1f}", "R3",
              status="OK" if r3.loc["All", "pct_lt_500m"] < 10 else "MISMATCH")
    r2 = T("reference", "R2_reference_pixels_summary").set_index("quantity")
    for c, (rm, tot, tr) in (("hanoi", ("853", "29,899", "10,673")), ("hcmc", ("267", "43,377", "10,284"))):
        claim("4.1", f"Removed by the common valid mask, {CITIES[c]}", rm, r2.iloc[1][c], "R2")
        claim("4.1", f"Reference pixels before the mask, {CITIES[c]}", tot, r2.iloc[0][c], "R2")
        claim("4.1", f"Training sample, {CITIES[c]}", tr, r2.iloc[3][c], "R2")

    sh = []
    for c in CITIES:
        w = md_tables(md_section(ANA / "prisma_s2_shift" / "shift.md", CITIES[c]))[0]
        sh.append(w.iloc[:, 3].astype(float).max())
    claim("4.2", "Median remaining PRISMA–S2 shift, max over cities and quadrants (px)", "0.07", max(sh),
          "no table (a4 shift.md)")
    d5 = T("data", "D5_prisma_bands_pcs").set_index("region")
    b = pd.read_csv(RES / "hanoi" / "extra" / "prisma_bands.csv")
    claim("4.2", "PRISMA bands removed", "52", len(b) - d5.loc["All", "bands_kept"], "D5")
    claim("4.2", "PRISMA bands kept", "187", d5.loc["All", "bands_kept"], "D5")
    claim("3.2", "PRISMA bands in the cube (Table datasets)", "239", len(b), "D5 note")
    rm = b[~b.kept & ~b.blank].sort_values("wavelength").wavelength.values
    cut = np.where(np.diff(rm) > 30)[0]
    rng = [(rm[i], rm[j]) for i, j in zip(np.r_[0, cut + 1], np.r_[cut, len(rm) - 1])]
    claim("4.2", "Removed ranges (nm)", "1350–1459, 1804–2045, 2449–2497",
          ", ".join(f"{a:.0f}–{z:.0f}" for a, z in rng), "D5 source (prisma_bands.csv)")
    claim("4.2", "PRISMA empty bands removed", "5", int(b.blank.sum()), "D5 source (prisma_bands.csv)")
    for r, (lo, hi) in {"VIS": (400, 700), "NIR": (700, 1000), "SWIR1": (1000, 1800), "SWIR2": (2045, 2445)}.items():
        ok = lo <= d5.loc[r, "wavelength_min_nm"] and d5.loc[r, "wavelength_max_nm"] <= hi
        claim("4.2", f"{r} region (nm)", f"{lo}–{hi}", f"{d5.loc[r, 'wavelength_min_nm']:.1f}–{d5.loc[r, 'wavelength_max_nm']:.1f}",
              "D5", status="OK" if ok else "MISMATCH")
    for c in CITIES:
        claim("4.2", f"PCs in the final model VIS/NIR/SWIR1/SWIR2, {CITIES[c]}", "2/3/2/1",
              "/".join(str(d5.loc[r, f"{c}_pcs_final"]) for r in ("VIS", "NIR", "SWIR1", "SWIR2")), "D5")
        claim("4", f"Table configs: Config 3 predictors (final model), {CITIES[c]}", "15",
              d5.loc["All", f"{c}_pcs_final"] + 7, "D5 (+ 2 S1 + 5 UCPs)")
    shp = {k: np.load(ROOT / "data" / "processed" / "hanoi" / f"ref_{k}.npy", mmap_mode="r").shape[1]
           for k in ("ucp", "s1", "s2_single", "s2_comp", "alphaearth", "tessera")}
    for k, n, v in ((0, "5", shp["ucp"]), (1, "16", shp["s2_single"] + shp["s1"] + shp["ucp"]),
                    (2, "25", shp["s2_comp"] + shp["s1"] + shp["ucp"]), (4, "69", shp["alphaearth"] + shp["ucp"]),
                    (5, "133", shp["tessera"] + shp["ucp"])):
        claim("4", f"Table configs: Config {k} predictors", n, v, "no table (data/processed/ref_*.npy)")
    claim("4.2", "S2 composite predictors", "18", shp["s2_comp"], "no table (data/processed/ref_s2_comp.npy)")

    for c in CITIES:
        d6 = T("data", f"D6_coverage_{c}")
        cf = d6[d6.item == "config"].reset_index(drop=True)
        for k in CONFIGS:
            ms = {("hanoi", 5): "97.4", ("hcmc", 5): "99.9", ("hcmc", 1): "99.8"}.get((c, k), "100 (complete)")
            v = cf.loc[k, "mapped_pct_of_aoi"]
            claim("4.4", f"Map coverage, {CITIES[c]} Config {k} (% of AOI)", ms,
                  f"{v:.3f} ({int(cf.loc[k, 'unclassified_pixels'])} unclassified px)", "D6",
                  status=("OK" if (cf.loc[k, "unclassified_pixels"] == 0 if ms.startswith("100") else
                                   same(ms, v)) else "MISMATCH"))

    rep += ["", "## 3. Manuscript, chapters 3–4 (AG_manuscript/main.tex)", "",
            "Every number quoted in Sections 3.1–4.6 and Tables datasets / configs, against the table that holds it "
            "(or its source file where no table is needed). NOT VERIFIABLE = no output in the repo holds the exact "
            "value; the bounds that can be computed are given. CHECK WORDING = the numbers are right but the sentence "
            "may need a qualifier.", "",
            "| Sect. | Quantity | Manuscript | Computed | Table | Result |", "|---|---|---|---|---|---|"] + rows

    # table references: Data availability cites the data sources table by number
    ms = (ROOT / "AG_manuscript" / "main.tex").read_text(encoding="utf-8")
    labels = re.findall(r"\\begin\{table\}.*?\\label\{([^}]+)\}", ms, flags=re.S)
    da = re.search(r"from the sources cited in Table (\d+)", ms)
    if da:
        n = int(da.group(1))
        cited = labels[n - 1] if n <= len(labels) else "none"
        real = labels.index("tab:datasets") + 1
        rep += ["", "**Table numbering.** Data availability: \"sources cited in Table "
                f"{n}\"; Table {n} is `{cited}`, the datasets table (`tab:datasets`) is Table {real}. "
                + ("OK" if cited == "tab:datasets" else "MISMATCH") + "."]
    readme_txt = (ROOT / "README.md").read_text(encoding="utf-8")
    for c, name in (("hanoi", "Hanoi"), ("hcmc", "HCMC")):
        g = re.search(rf"- {name}: ([\d,]+) of ([\d,]+) LCZ G pixels, ([\d.]+) zero bands on average", readme_txt)
        if not g:
            rep += ["", f"**Repository README.** 'PRISMA zero values': no line for {name}. MISMATCH."]
            continue
        px = pd.read_parquet(ROOT / "data" / "processed" / c / "ref_pixels.parquet")
        z = np.load(ROOT / "data" / "processed" / c / "ref_prisma.npy")[(px.lcz == 17).values] == 0
        r1 = T("reference", f"R1_reference_per_class_{c}").set_index("lcz")
        assert len(z) == r1.loc["G", "valid_pixels"]
        ours = f"{int(z.any(1).sum()):,} of {len(z):,} LCZ G pixels, {z.sum(1).mean():.{len(g.group(3).split('.')[1]) if '.' in g.group(3) else 0}f} zero bands"
        theirs = f"{g.group(1)} of {g.group(2)} LCZ G pixels, {g.group(3)} zero bands"
        rep += ["", f"**Repository README.** 'PRISMA zero values', {name}: \"{theirs}\"; reference pixels "
                f"(data/processed/{c}/ref_prisma.npy, R1): {ours}. " + ("OK" if ours == theirs else "MISMATCH") + "."]
    return sum("| MISMATCH" in r for r in rows), sum("NOT VERIFIABLE" in r or "CHECK WORDING" in r for r in rows)


def check():
    rep = ["# Check of the tables against Results_Summary and the manuscript", "",
           "Written by `python scripts/12_tables.py --check`.", ""]
    n1 = check_results_summary(rep)
    n2, n2all = check_results_summary_text(rep)
    n3, n4 = check_manuscript(rep)
    rep[3:3] = [f"Summary: {n1} report table(s) with a mismatch; {n2} of {n2all} statements of the report text "
                f"mismatch; {n3} manuscript mismatch(es); {n4} manuscript item(s) not verifiable or to check.", ""]
    (OUT / "CHECK.md").write_text("\n".join(rep) + "\n", encoding="utf-8")
    print(rep[3])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="also compare with Results_Summary and the manuscript")
    args = ap.parse_args()
    for old in list(OUT.glob("*/*.csv")) + list(OUT.glob("*/*.md")):
        old.unlink()
    data_tables()
    reference_tables()
    accuracy_tables()
    readme()
    written = {p.relative_to(OUT).as_posix() for p in OUT.glob("*/*.*")}
    indexed = {f"{e['group']}/{e['stem']}.{x}" for e in INDEX for x in ("csv", "md")}
    assert written == indexed, (written ^ indexed)
    print(f"{len(INDEX)} tables ({len(written)} files) written to {OUT}")
    if args.check:
        check()
