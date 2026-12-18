"""One-off analysis: remaining shift between the co-registered PRISMA red band (664.89 nm) and the S2 single-date B4,
both on the 30 m grid (data/processed/<city>/prisma.tif and s2_single.tif), both cities.
Phase correlation (skimage, upsample_factor 20, so 0.05 px steps), S2 = reference, PRISMA = moving; the shift is
what PRISMA would need to match S2 (row, col, in pixels; 1 px = 30 m).
  1. Windows: 128 x 128 px windows (50 % overlap) fully inside the valid area, median per quadrant and for the
     whole AOI. Main result: no mask edges inside the windows.
  2. Masked: the whole AOI and its four quadrants as one image each (invalid pixels set to 0, Hann taper). The
     shared AOI edge can bias this towards 0, so it is only a cross-check.
  3. Test: S2 windows shifted by a known (+0.40, -0.30) px must be recovered.
Outputs: results/analysis/prisma_s2_shift/shift.md, <city>_windows.csv. Usage: python analysis/a4_prisma_s2_shift.py"""
import _common as C
import numpy as np
import pandas as pd
import rasterio
from scipy import ndimage
from skimage.registration import phase_cross_correlation as pcc

from src.io import load_cfg

OUT = C.out_dir("prisma_s2_shift")
PRISMA_BAND, S2_BAND, W, UP = "VIS_664.89", "B4", 128, 20
KNOWN = (0.40, -0.30)


def band(path, name):
    with rasterio.open(path) as s:
        return s.read(list(s.descriptions).index(name) + 1).astype("float64")


def taper(a, m=None):
    """Standardise (over the valid pixels) and apply a Hann window; invalid pixels -> 0."""
    m = np.ones(a.shape, bool) if m is None else m
    z = np.zeros_like(a)
    z[m] = (a[m] - a[m].mean()) / a[m].std()
    return z * np.outer(np.hanning(a.shape[0]), np.hanning(a.shape[1]))


def shift(ref, mov, m=None):
    return pcc(taper(ref, m), taper(mov, m), upsample_factor=UP, normalization=None)[0]


def fmt(s):
    return f"({s[0]:+.2f}, {s[1]:+.2f})", f"{np.hypot(*s):.2f}"


lines = ["# Remaining shift between PRISMA and S2 (30 m grid)", "",
         "PRISMA 664.89 nm vs S2 single-date B4, phase correlation with 0.05 px steps. Shift = (row, col) in pixels "
         "that PRISMA would need to match S2; |shift| in pixels (× 30 m).", ""]
for city, name in C.NAMES.items():
    cfg = load_cfg(city)
    proc = cfg["paths"]["processed"]
    p, s2 = band(proc / "prisma.tif", PRISMA_BAND), band(proc / "s2_single.tif", S2_BAND)
    m = np.isfinite(p) & np.isfinite(s2) & (p > 0)
    r, k = np.where(m)
    r0, r1, k0, k1 = r.min(), r.max() + 1, k.min(), k.max() + 1
    rm, km = (r0 + r1) // 2, (k0 + k1) // 2
    res, quad, wins = [], [], []
    for a in range(0, p.shape[0] - W + 1, W // 2):
        for b in range(0, p.shape[1] - W + 1, W // 2):
            sl = (slice(a, a + W), slice(b, b + W))
            if m[sl].all():
                res.append(shift(s2[sl], p[sl]))
                quad.append(("N" if a + W / 2 < rm else "S") + ("W" if b + W / 2 < km else "E"))
                wins.append((a, b))
    res, quad = np.array(res), np.array(quad)
    pd.DataFrame({"row0": [w[0] for w in wins], "col0": [w[1] for w in wins], "quadrant": quad,
                  "shift_row": res[:, 0], "shift_col": res[:, 1]}).to_csv(OUT / f"{city}_windows.csv", index=False)
    t1 = []
    for q in ["full", "NW", "NE", "SW", "SE"]:
        s = res if q == "full" else res[quad == q]
        iqr = np.percentile(s, 75, 0) - np.percentile(s, 25, 0)
        t1.append([q, len(s), *fmt(np.median(s, 0)), f"({iqr[0]:.2f}, {iqr[1]:.2f})"])
    regions = {"full": (r0, r1, k0, k1), "NW": (r0, rm, k0, km), "NE": (r0, rm, km, k1),
               "SW": (rm, r1, k0, km), "SE": (rm, r1, km, k1)}
    t2 = [[q, *fmt(shift(s2[a:b, c:d], p[a:b, c:d], m[a:b, c:d]))] for q, (a, b, c, d) in regions.items()]
    rec = []
    for a, b in [w for w in wins if w[0] >= 8 and w[1] >= 8][:10]:
        big = s2[a - 8:a + W + 8, b - 8:b + W + 8]
        tt = ndimage.shift(np.nan_to_num(big, nan=np.nanmean(big)), KNOWN, order=3, mode="nearest")
        rec.append(-shift(s2[a:a + W, b:b + W], tt[8:8 + W, 8:8 + W]))
    lines += [f"## {name}", "",
              f"PRISMA: `{cfg['paths']['prisma_tif'].name}`; S2 single date {cfg['dates']['s2_single']}. "
              f"{m.sum()} valid pixels, r(PRISMA, S2) = {np.corrcoef(p[m], s2[m])[0, 1]:.3f}.", "",
              f"1. Windows of {W} px fully inside the valid area: median shift and IQR", "",
              pd.DataFrame(t1, columns=["area", "windows", "shift (px)", "|shift| (px)", "IQR (px)"]).to_markdown(index=False), "",
              "2. Masked regions (cross-check)", "",
              pd.DataFrame(t2, columns=["area", "shift (px)", "|shift| (px)"]).to_markdown(index=False), "",
              f"3. Test: known ({KNOWN[0]:+.2f}, {KNOWN[1]:+.2f}) px recovered as {fmt(np.median(rec, 0))[0]} px", ""]
C.write_md(OUT / "shift.md", lines)
