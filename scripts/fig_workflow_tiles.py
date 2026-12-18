"""Small image tiles of one Hanoi window for the workflow figure of the LCZ paper.

Reads only the aligned 30 m layers of the pipeline (data/processed/hanoi/*.tif), the reference polygon raster
and the final Config 4 map; writes only to results/fig_workflow_tiles/.

  python scripts/fig_workflow_tiles.py --propose        ranks 200 x 200 px windows, writes window_candidates.png/.json
  python scripts/fig_workflow_tiles.py --candidate N    exports every tile of candidate N (1-3), contact sheet, README, zip
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import src  # first: clears a conflicting PROJ/GDAL install from the environment
import geopandas as gpd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import rasterio
from PIL import Image
from rasterio.transform import Affine
from rasterio.windows import Window
from sklearn.decomposition import PCA

from src.grid import load_aoi, load_grid
from src.io import ROOT, load_cfg
from src.model import LAYERS
from src.reference import LCZ, lcz_label

N, UP = 200, 5                       # window size (grid px) and upscaling factor -> 1000 x 1000 PNG
STRIDE, MIN_GAP = 10, 120            # search step and minimum offset between the 3 proposed windows (px)
VALID, INVALID = "#F1F1F1", "#E58A2B"
RAMPS = {"BSF": "Reds", "TCH": "Greens", "SVF": "Blues"}        # light-to-dark single-hue ramps

cfg = load_cfg("hanoi")
P, g = cfg["paths"], load_grid(cfg)
proc = P["processed"]
OUT = ROOT / "results" / "fig_workflow_tiles"
LCZ_TIF = P["results"] / "extra" / "lcz_config4.tif"
T = Affine(*g["transform"])


def rel(p):
    return Path(p).resolve().relative_to(ROOT).as_posix()


def band_index(path, names):
    with rasterio.open(path) as s:
        d = list(s.descriptions)
    return [d.index(n) + 1 for n in names]


def read(path, bands=None, win=None):
    """Bands of an aligned layer as float32 [b, r, c], nodata -> NaN (whole grid or a window)."""
    with rasterio.open(path) as s:
        a = s.read(bands, window=win, masked=True).astype("float32").filled(np.nan)
    return a[None] if a.ndim == 2 else a


def finite_all(path, win=None):
    """True where every band of the layer has data (read band by band to save memory)."""
    with rasterio.open(path) as s:
        n = s.count
    m = None
    for b in range(1, n + 1):
        f = np.isfinite(read(path, b, win)[0])
        m = f if m is None else m & f
    return m


def common_valid(win=None):
    """Common valid mask of the pipeline (04_data_checks / 06_folds): data in every layer of every config."""
    return np.logical_and.reduce([finite_all(proc / f"{l}.tif", win) for l in LAYERS])


def lcz_of_pid():
    p = gpd.read_file(proc / "polygons.gpkg")
    return dict(zip(p.pid.astype(int), p.lcz.astype(int))), p


def polygon_raster(win):
    """LCZ code (0 = none) of the reference pixels: ref_pid.tif (06_folds input) mapped through polygons.gpkg."""
    pid = np.nan_to_num(read(proc / "ref_pid.tif", 1, win)[0]).astype(int)
    lut, _ = lcz_of_pid()
    out = np.zeros_like(pid)
    for k, c in lut.items():
        out[pid == k] = c
    return out, pid


def box_sum(a):
    """Sum of a over every N x N window (top-left indexed), via an integral image."""
    s = np.pad(a.astype("float64"), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    return s[N:, N:] - s[:-N, N:] - s[N:, :-N] + s[:-N, :-N]


def win_bounds(r0, c0):
    l, t = T * (c0, r0)
    r, b = T * (c0 + N, r0 + N)
    return l, b, r, t


# ---------------------------------------------------------------- display helpers
def stretch(a, lo=None, hi=None):
    """2-98 % stretch over the finite pixels of a (or given lo/hi) -> 0..1, NaN kept."""
    v = a[np.isfinite(a)]
    if lo is None:
        lo, hi = np.percentile(v, [2, 98])
    return np.clip((a - lo) / (hi - lo), 0, 1), float(lo), float(hi)


def rgba(rgb01, alpha):
    """[3, r, c] in 0..1 + alpha mask -> uint8 RGBA [r, c, 4]; transparent pixels set to 0 (never shown)."""
    x = np.nan_to_num(np.moveaxis(rgb01, 0, 2))
    out = np.zeros(x.shape[:2] + (4,), "uint8")
    out[..., :3] = np.round(x * 255)
    out[..., 3] = np.where(alpha, 255, 0)
    out[~alpha, :3] = 0
    return out


def save_tile(img, name):
    big = np.repeat(np.repeat(img, UP, 0), UP, 1)                  # nearest-neighbour upscaling
    assert big.shape[:2] == (N * UP, N * UP)
    Image.fromarray(big, "RGBA").save(OUT / name)
    return OUT / name


def hex_rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255


def classes_rgba(codes, colors):
    """Integer raster -> RGBA with a colour per code; codes without a colour are transparent."""
    img = np.zeros(codes.shape + (4,), "uint8")
    for c, h in colors.items():
        m = codes == c
        img[m, :3] = np.round(hex_rgb(h) * 255)
        img[m, 3] = 255
    return img


def grey(a, lo=None, hi=None):
    s, lo, hi = stretch(a, lo, hi)
    return rgba(np.stack([s, s, s]), np.isfinite(a)), lo, hi


def ramp(a, cmap):
    s, lo, hi = stretch(a)
    c = plt.get_cmap(cmap)(np.nan_to_num(s))[..., :3]
    return rgba(np.moveaxis(c, 2, 0), np.isfinite(a)), lo, hi


def true_colour(rgb, lims=None):
    ok = np.isfinite(rgb).all(0)
    out, used = np.full(rgb.shape, np.nan, "float32"), []
    for i in range(3):
        b = np.where(ok, rgb[i], np.nan)
        lo, hi = lims[i] if lims else (None, None)
        out[i], lo, hi = stretch(b, lo, hi)
        used.append((lo, hi))
    return rgba(out, ok), used


def pca_rgb(emb):
    """First 3 PCs of the embedding over the valid pixels of the window, each 2-98 % stretched (display only)."""
    ok = np.isfinite(emb).all(0)
    X = emb[:, ok].T
    p = PCA(3).fit(X)
    pcs = np.full((3,) + ok.shape, np.nan, "float32")
    pcs[:, ok] = p.transform(X).T
    img, used = true_colour(pcs)
    return img, used, p.explained_variance_ratio_


def lcz_colors(classes):
    return {int(c): LCZ[int(c)][2] for c in classes}


# ---------------------------------------------------------------- step 1: propose windows
def propose():
    aoi = load_aoi(cfg, g)
    print("reading layers for the window search ...")
    tess_nd = ~finite_all(proc / "tessera.tif")
    s2 = read(proc / "s2_comp.tif", band_index(proc / "s2_comp.tif", ["B3_p50", "B4_p50", "B8A_p50", "B11_p50"]))
    b3, b4, b8a, b11 = s2
    with np.errstate(invalid="ignore", divide="ignore"):
        water = ((b3 - b11) / (b3 + b11)) > 0.1                    # MNDWI (2025 median)
        veg = ((b8a - b4) / (b8a + b4)) > 0.5                      # NDVI: vegetation or farmland
    bsf = read(proc / "ucp.tif", band_index(proc / "ucp.tif", ["BSF"]))[0]
    built = np.nan_to_num(bsf) > 0.30                              # dense built-up: > 30 % building cover
    codes, _ = polygon_raster(None)

    A = N * N
    full = box_sum(aoi) == A
    f = {"tessera_nodata": box_sum(tess_nd & aoi) / A, "water": box_sum(water & aoi) / A,
         "built": box_sum(built & aoi) / A, "veg": box_sum(veg & aoi) / A}
    cls = [c for c in np.unique(codes) if c]
    px = np.stack([box_sum(codes == c) for c in cls])               # reference pixels per class and window
    ncls = (px >= 5).sum(0)
    ok = full & (f["tessera_nodata"] >= 0.01) & (f["tessera_nodata"] <= 0.05) & (f["water"] >= 0.02) \
        & (f["built"] >= 0.10) & (f["veg"] >= 0.10) & (ncls >= 4)
    grid_mask = np.zeros_like(ok)
    grid_mask[::STRIDE, ::STRIDE] = True
    ok &= grid_mask
    print(f"{ok.sum()} windows (stride {STRIDE} px) meet every criterion")
    if not ok.any():
        sys.exit("no window meets the criteria")
    score = (ncls + np.minimum(f["water"] / 0.10, 1) + np.minimum(f["built"] / 0.25, 1)
             + np.minimum(f["veg"] / 0.25, 1) + np.minimum(px.sum(0) / 1500, 1)
             - np.abs(f["tessera_nodata"] - 0.025) / 0.025 * 0.5)
    r, c = np.nonzero(ok)
    order = np.argsort(-score[r, c])
    picks = []
    for i in order:
        if all(max(abs(r[i] - a), abs(c[i] - b)) >= MIN_GAP for a, b in picks):
            picks.append((int(r[i]), int(c[i])))
        if len(picks) == 3:
            break

    cands = []
    for k, (r0, c0) in enumerate(picks, 1):
        here = {int(cl): int(px[j, r0, c0]) for j, cl in enumerate(cls) if px[j, r0, c0] > 0}
        cands.append({"id": k, "row": r0, "col": c0, "bounds_epsg32648": win_bounds(r0, c0),
                      "tessera_nodata_pct": round(100 * float(f["tessera_nodata"][r0, c0]), 2),
                      "water_pct": round(100 * float(f["water"][r0, c0]), 1),
                      "dense_built_pct": round(100 * float(f["built"][r0, c0]), 1),
                      "veg_pct": round(100 * float(f["veg"][r0, c0]), 1),
                      "lcz_ref_pixels": {LCZ[c][0]: n for c, n in sorted(here.items())},
                      "score": round(float(score[r0, c0]), 2)})
    OUT.mkdir(parents=True, exist_ok=True)
    json.dump({"criteria": {"window_px": N, "inside_aoi": True, "tessera_nodata_pct": [1, 5],
                            "water (MNDWI > 0.1, S2 2025 median) min %": 2,
                            "dense built-up (BSF > 0.30) min %": 10, "vegetation/farmland (NDVI > 0.5) min %": 10,
                            "LCZ classes with >= 5 reference px": 4},
               "candidates": cands}, open(OUT / "window_candidates.json", "w"), indent=1)

    fig, axes = plt.subplots(3, 3, figsize=(12, 13.4))
    for k, cd in enumerate(cands):
        win = Window(cd["col"], cd["row"], N, N)
        s2s = read(proc / "s2_single.tif", band_index(proc / "s2_single.tif", ["B4", "B3", "B2"]), win)
        tess = read(proc / "tessera.tif", None, win)
        lcz, _ = polygon_raster(win)
        imgs = [true_colour(s2s)[0], pca_rgb(tess)[0], classes_rgba(lcz, lcz_colors(np.unique(lcz[lcz > 0])))]
        for j, (ax, im, t) in enumerate(zip(axes[k], imgs, ["S2 2025-11-13 (B4,B3,B2)", "TESSERA PC1-3",
                                                             "Reference polygons"])):
            ax.set_facecolor("#d9d9d9" if j < 2 else "white")
            ax.imshow(im, interpolation="nearest")
            ax.set_xticks([]), ax.set_yticks([])
            ax.set_title(t, fontsize=9)
        l, b, r_, t = cd["bounds_epsg32648"]
        axes[k, 0].set_ylabel(f"Candidate {cd['id']}\nrow {cd['row']}, col {cd['col']}\nx {l:.0f}-{r_:.0f}\n"
                              f"y {b:.0f}-{t:.0f}", fontsize=9)
        axes[k, 2].text(1.03, 0.5, f"TESSERA nodata {cd['tessera_nodata_pct']} %\nwater {cd['water_pct']} %\n"
                        f"dense built {cd['dense_built_pct']} %\nveg./farm {cd['veg_pct']} %\n"
                        f"LCZ (ref px):\n" + "\n".join(f"  {c}: {n}" for c, n in cd["lcz_ref_pixels"].items()),
                        transform=axes[k, 2].transAxes, va="center", fontsize=8.5)
    fig.subplots_adjust(left=0.1, right=0.84, top=0.97, bottom=0.02, wspace=0.05, hspace=0.12)
    fig.savefig(OUT / "window_candidates.png", dpi=110)
    print(json.dumps(cands, indent=1))
    print("written", OUT / "window_candidates.png")


# ---------------------------------------------------------------- step 2: export the tiles
def export(cid):
    cd = next(c for c in json.load(open(OUT / "window_candidates.json"))["candidates"] if c["id"] == cid)
    r0, c0 = cd["row"], cd["col"]
    win = Window(c0, r0, N, N)
    aoi = load_aoi(cfg, g)[r0:r0 + N, c0:c0 + N]
    assert aoi.all(), "window not fully inside the AOI"
    for p in OUT.glob("*.png"):
        if p.name != "window_candidates.png":
            p.unlink()
    rows = []                                                      # (file, source, display note)

    # A: reference polygons
    lcz, pid = polygon_raster(win)
    present = sorted(int(c) for c in np.unique(lcz[lcz > 0]))
    save_tile(classes_rgba(lcz, lcz_colors(present)), "A_polygons.png")
    rows.append(("A_polygons.png", f"{rel(proc / 'ref_pid.tif')} (pid) + {rel(proc / 'polygons.gpkg')} (LCZ of pid)",
                 "LCZ colours (src/reference.py, WUDAPT); pixel centre inside polygon; no polygon = transparent"))

    # B: UCPs
    ucp = proc / "ucp.tif"
    for tag, name in (("B1", "BSF"), ("B2", "TCH"), ("B3", "SVF")):
        a = read(ucp, band_index(ucp, [name]), win)[0]
        img, lo, hi = ramp(a, RAMPS[name])
        save_tile(img, f"{tag}_{name}.png")
        rows.append((f"{tag}_{name}.png", f"{rel(ucp)} band {name}",
                     f"matplotlib '{RAMPS[name]}' ramp, low = light; 2-98 %: {lo:.4g} to {hi:.4g}"))

    # C: S1 VV
    s1 = proc / "s1.tif"
    img, lo, hi = grey(read(s1, band_index(s1, ["VV_dB"]), win)[0])
    save_tile(img, "C_S1.png")
    rows.append(("C_S1.png", f"{rel(s1)} band VV_dB (2025 median, orbit {cfg['s1_orbit']} asc.)",
                 f"greyscale; 2-98 %: {lo:.2f} to {hi:.2f} dB"))

    # D, E: S2 single date and composite, the same stretch (from D)
    s2s, s2c = proc / "s2_single.tif", proc / "s2_comp.tif"
    img, lims = true_colour(read(s2s, band_index(s2s, ["B4", "B3", "B2"]), win))
    save_tile(img, "D_S2_single.png")
    st = "; ".join(f"{b} {lo:.4f} to {hi:.4f}" for b, (lo, hi) in zip(["B4", "B3", "B2"], lims))
    rows.append(("D_S2_single.png", f"{rel(s2s)} bands B4, B3, B2 ({cfg['dates']['s2_single']})",
                 f"reflectance, per-band 2-98 %: {st}"))
    img, _ = true_colour(read(s2c, band_index(s2c, ["B4_p50", "B3_p50", "B2_p50"]), win), lims)
    save_tile(img, "E_S2_composite.png")
    rows.append(("E_S2_composite.png", f"{rel(s2c)} bands B4_p50, B3_p50, B2_p50 (2025 median)",
                 "same stretch as D_S2_single.png"))

    # F: PRISMA, bands nearest the target wavelengths (kept bands of the pipeline)
    pr = proc / "prisma.tif"
    with rasterio.open(pr) as s:
        desc = list(s.descriptions)
    wl = np.array([float(d.split("_")[1]) for d in desc])
    near = {t: int(np.argmin(np.abs(wl - t))) for t in (665, 560, 490, 850, 1650)}
    used_wl = {t: (desc[i], wl[i]) for t, i in near.items()}
    img, lims = true_colour(read(pr, [near[t] + 1 for t in (665, 560, 490)], win))
    save_tile(img, "F1_PRISMA_RGB.png")
    st = "; ".join(f"{wl[near[t]]:.2f} nm {lo:.4f} to {hi:.4f}" for t, (lo, hi) in zip((665, 560, 490), lims))
    rows.append(("F1_PRISMA_RGB.png", f"{rel(pr)} bands {', '.join(desc[near[t]] for t in (665, 560, 490))}",
                 f"per-band 2-98 %: {st}"))
    for tag, t, nm in (("F2", 850, "NIR"), ("F3", 1650, "SWIR")):
        img, lo, hi = grey(read(pr, near[t] + 1, win)[0])
        save_tile(img, f"{tag}_PRISMA_{nm}.png")
        rows.append((f"{tag}_PRISMA_{nm}.png", f"{rel(pr)} band {desc[near[t]]}",
                     f"greyscale; 2-98 %: {lo:.4f} to {hi:.4f}"))

    # G, H: embeddings, first 3 PCs (fitted on the window's valid pixels; display only)
    pcs_note = {}
    for tag, layer, n in (("G", "alphaearth", 64), ("H", "tessera", 128)):
        p = proc / f"{layer}.tif"
        img, lims, evr = pca_rgb(read(p, None, win))
        name = f"{tag}_{'AlphaEarth' if layer == 'alphaearth' else 'TESSERA'}.png"
        save_tile(img, name)
        st = "; ".join(f"PC{i + 1} {lo:.3f} to {hi:.3f}" for i, (lo, hi) in enumerate(lims))
        rows.append((name, f"{rel(p)} ({n} bands)", f"PC1-3 as R, G, B (explained var. "
                     f"{', '.join(f'{100 * v:.1f}' for v in evr)} %); 2-98 %: {st}"))
        pcs_note[layer] = evr

    # I: common valid mask over every pixel of the window
    valid = common_valid(win)
    save_tile(classes_rgba(valid.astype(int), {1: VALID, 0: INVALID}), "I_valid_mask.png")
    rows.append(("I_valid_mask.png", "all 7 layers: " + ", ".join(rel(proc / f"{l}.tif") for l in LAYERS),
                 f"valid (data in every band of every layer) {VALID}, invalid {INVALID}"))
    tess_nd = ~finite_all(proc / "tessera.tif", win)
    lay_nd = {l: 100 * (~finite_all(proc / f"{l}.tif", win)).mean() for l in LAYERS}

    # J: final Config 4 map
    m = np.nan_to_num(read(LCZ_TIF, 1, win)[0]).astype(int)
    save_tile(classes_rgba(m, lcz_colors(np.unique(m[m > 0]))), "J_LCZ_map.png")
    rows.append(("J_LCZ_map.png", f"{rel(LCZ_TIF)} (final Config 4: AlphaEarth + UCPs)",
                 "LCZ colours (src/reference.py, WUDAPT); 0 = no prediction = transparent"))

    contact_sheet([r[0] for r in rows])
    readme(cd, rows, used_wl, present, lcz, pid, tess_nd, valid, lay_nd, m)
    z = shutil.make_archive(str(OUT.parent / "fig_workflow_tiles_tmp"), "zip", OUT.parent, OUT.name)
    shutil.move(z, OUT / "fig_workflow_tiles.zip")
    print("written", OUT / "fig_workflow_tiles.zip")


def contact_sheet(names):
    n = len(names)
    cols = 4
    fig, axes = plt.subplots(int(np.ceil(n / cols)), cols, figsize=(13, 3.55 * np.ceil(n / cols)))
    chk = (np.indices((N * UP // 25, N * UP // 25)).sum(0) % 2)[..., None] * 25 + 205   # checkerboard = transparent
    chk = np.repeat(np.repeat(chk, 25, 0), 25, 1).astype("uint8").repeat(3, 2)
    for ax in axes.flat:
        ax.axis("off")
    for ax, nm in zip(axes.flat, names):
        ax.imshow(chk)
        ax.imshow(np.asarray(Image.open(OUT / nm)), interpolation="nearest")
        ax.set_title(nm, fontsize=10)
    fig.text(0.5, 0.005, "grey checkerboard = transparent (nodata / no polygon)", ha="center", fontsize=9)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.97, bottom=0.03, wspace=0.04, hspace=0.12)
    fig.savefig(OUT / "contact_sheet.png", dpi=110)
    plt.close(fig)


def readme(cd, rows, used_wl, present, lcz, pid, tess_nd, valid, lay_nd, m):
    l, b, r, t = cd["bounds_epsg32648"]
    lut, polys = lcz_of_pid()
    pids = np.unique(pid[pid > 0])
    sel = polys[polys.pid.isin(pids)]
    from shapely.geometry import box
    touching = polys[polys.intersects(box(l, b, r, t))]
    tab = ["| LCZ | reference pixels in window | polygons with pixels in window (original / added) |",
           "|:--|--:|--:|"]
    for c in present:
        s = sel[sel.lcz == c]
        tab.append(f"| {lcz_label(c)} | {int((lcz == c).sum())} | {len(s)} ({(s.source == 'original').sum()} / "
                   f"{(s.source == 'added').sum()}) |")
    L = ["# Workflow figure tiles (Hanoi)", "",
         "Made by `scripts/fig_workflow_tiles.py` (`--propose`, then `--candidate "
         f"{cd['id']}`). Every tile shows the same window of the 30 m PRISMA grid.", "",
         "## Window", "",
         f"- 200 x 200 px of 30 m = 6 x 6 km, grid rows {cd['row']}-{cd['row'] + N - 1}, "
         f"columns {cd['col']}-{cd['col'] + N - 1} (grid `{rel(proc / 'grid.json')}`)",
         f"- Bounds, EPSG:32648: left {l:.0f}, bottom {b:.0f}, right {r:.0f}, top {t:.0f}",
         "- Fully inside the AOI (PRISMA scene minus the 3 px border).",
         f"- Land cover in the window (selection criteria): water {cd['water_pct']} % (MNDWI > 0.1, S2 2025 median), "
         f"dense built-up {cd['dense_built_pct']} % (BSF > 0.30), vegetation or farmland {cd['veg_pct']} % "
         "(NDVI > 0.5, S2 2025 median).", "",
         "## Format", "",
         "- PNG RGBA, 1000 x 1000 px: each 30 m pixel is a 5 x 5 block (nearest neighbour). No axes, text or margin.",
         "- Continuous layers: 2-98 % stretch over the window's pixels with data (nodata excluded); "
         "true-colour tiles are stretched per band. E uses the stretch of D.",
         "- Nodata (and, in A, pixels outside any polygon) are transparent (alpha 0).",
         "- G and H: PCA fitted on the window's valid pixels of the embedding; for display only "
         "(PC signs and colours are arbitrary).", "",
         "## Tiles", "", "| tile | source | display |", "|:--|:--|:--|"]
    L += [f"| {a} | `{s}` | {d} |" if "`" not in s else f"| {a} | {s} | {d} |" for a, s, d in rows]
    L += ["", "## PRISMA wavelengths", "", "| target (nm) | band used | wavelength (nm) |", "|--:|:--|--:|"]
    L += [f"| {tg} | {d} | {w:.2f} |" for tg, (d, w) in used_wl.items()]
    L += ["", "Bands come from `data/processed/hanoi/prisma.tif` (bands kept by the pipeline).", "",
          "## Nodata and valid mask", "",
          f"- TESSERA nodata: {100 * tess_nd.mean():.2f} % of the window ({int(tess_nd.sum())} px).",
          f"- Common valid mask: {100 * (~valid).mean():.2f} % invalid ({int((~valid).sum())} px), "
          f"{100 * valid.mean():.2f} % valid.",
          "- Nodata per layer in the window: " + ", ".join(f"{k} {v:.2f} %" for k, v in lay_nd.items()) + ".",
          f"- Config 4 map without prediction (transparent in J): {100 * (m == 0).mean():.2f} %.", "",
          "## LCZ classes of the reference polygons in the window", "",
          f"{len(present)} classes. Pixels = reference raster `ref_pid.tif` (pixel centre inside the polygon), "
          "as in the pipeline.", ""] + tab + [
          "", f"Polygons intersecting the window, including those with no pixel centre inside: {len(touching)}.", ""]
    (OUT / "README.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    gr = ap.add_mutually_exclusive_group(required=True)
    gr.add_argument("--propose", action="store_true")
    gr.add_argument("--candidate", type=int, choices=[1, 2, 3])
    a = ap.parse_args()
    propose() if a.propose else export(a.candidate)
