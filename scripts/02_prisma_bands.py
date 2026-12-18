"""PRISMA bands: TIF vs .he5 check, SNR over homogeneous areas, removed bands and PCA regions by wavelength."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import src  # first: clears a conflicting PROJ/GDAL install from the environment
import numpy as np
import pandas as pd

from src.io import city_arg, save_md
from src.plots import snr_plot
from src.prisma import check_tif_vs_he5, he5_bands, kept_mask, region_of, snr_homogeneous

cfg, args = city_arg(("--new-bands", dict(action="store_true", help="accept a band table that differs from the existing one")))
P, pc = cfg["paths"], cfg["prisma"]
ex = P["results"] / "extra"

# 1. Which .he5 band is each TIF band? (reported, not a hard stop)
tbl, cand, n_tif, desc = check_tif_vs_he5(P["prisma_tif"], P["prisma_he5"])
n_he5 = len(he5_bands(P["prisma_he5"]))
lines = [f"# PRISMA band check ({cfg['city']})", "",
         f"- Features: `{P['prisma_tif'].name}` (co-registered), {n_tif} bands; grid and AOI from `{P['grid_tif'].name}`",
         f"- Reference: `{P['prisma_he5'].name}` (L2D), {n_he5} bands",
         f"- TIF band descriptions: {'none' if not any(desc) else 'present'}", "",
         "Correlation of the TIF mean spectrum with each candidate .he5 band order:", "",
         cand.to_markdown(index=False, floatfmt=".5f"), ""]
if tbl is None:
    lines.append("**No candidate order matches the TIF band count: wavelengths cannot be assigned.**")
    (ex / "prisma_band_check.md").write_text("\n".join(lines), encoding="utf-8")
    sys.exit("band count mismatch, see prisma_band_check.md")
lines.append(f"Chosen order: **{cand.sort_values('r', ascending=False).iloc[0]['order']}**")

# 2. SNR per band on the native L2D cube
snr, n_win = snr_homogeneous(P["prisma_he5"], he5_bands(P["prisma_he5"]))
b = he5_bands(P["prisma_he5"]).assign(snr=snr)
tbl = tbl.merge(b[["detector", "cube_idx", "snr"]], on=["detector", "cube_idx"], how="left")

# 3. Removed bands and regions, by wavelength
tbl["kept"] = kept_mask(tbl.wavelength, tbl.blank, pc["remove_nm"])
tbl["region"] = [r if k else None for r, k in zip(region_of(tbl.wavelength, pc["regions"]), tbl.kept)]
old = ex / "prisma_bands.csv"
if old.exists():                                   # e.g. after a new co-registration: same bands, same regions
    o = pd.read_csv(old)
    same = len(o) == len(tbl) and all((o[c].fillna("").astype(str) == tbl[c].fillna("").astype(str)).all()
                                      for c in ("tif_band", "detector", "cube_idx", "kept", "region"))
    if not same and not args.new_bands:
        sys.exit("band order / kept bands / regions differ from the existing prisma_bands.csv (use --new-bands)")
    print("band table: same order, kept bands and regions as before" if same else "band table changed (--new-bands)")
tbl.to_csv(old, index=False)
n_rm, n_kept = int((~tbl.kept).sum()), int(tbl.kept.sum())
lines += ["", f"Removed: {n_rm} bands ({int(tbl.blank.sum())} empty + ranges {pc['remove_nm']} nm); kept: {n_kept}"
          + ("" if (n_rm, n_kept) == (52, 187) else "  **(differs from the expected 52 / 187)**"),
          f"SNR from the {n_win} most homogeneous 5 x 5 land windows (NDWI <= 0) of the L2D cube.", "",
          tbl[tbl.kept].groupby("region").wavelength.agg(["count", "min", "max"])
          .reindex(list(pc["regions"])).to_markdown(floatfmt=".2f")]
(ex / "prisma_band_check.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
save_md(tbl[~tbl.kept][["tif_band", "detector", "wavelength", "blank", "snr"]],
        ex / "prisma_removed_bands.md", floatfmt=".2f", title=f"Removed PRISMA bands ({n_rm})")

ok = ~tbl.blank
snr_plot(tbl.wavelength[ok].values, tbl.snr[ok].values, tbl.kept[ok].values, pc["remove_nm"],
         ex / "prisma_snr.png")
print("\n".join(lines))
