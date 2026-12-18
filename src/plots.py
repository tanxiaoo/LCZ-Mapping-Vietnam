"""Paper figures (Applied Geomatics): exact print width 84 mm (Arial 8 pt) or 174 mm (Arial 10.7 pt), 600 dpi.
The manuscript text is only 130.7 mm wide (sn-jnl.cls), so a 174 mm figure is shrunk to 75% there: 10.7 pt prints as 8 pt.
Maps show the AOI (PRISMA scene) on OpenStreetMap Standard with the city boundary on top."""
import geopandas as gpd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import rasterio
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Polygon, Rectangle
from rasterio.transform import from_bounds
from rasterio.warp import Resampling, reproject, transform_bounds

from src.grid import bounds, load_grid
from src.reference import LCZ, lcz_label

DPI, FS = 600, 8           # journal: >= 600 dpi for maps with labels, lettering 8-12 pt, one size
ONE_COL, FULL = 84, 174    # figure widths allowed by the journal (mm)
MAX_H = 234                # maximum figure height (mm)
FS_FULL = 10.7             # lettering of the 174 mm figures (pt): 8 pt once shrunk to the manuscript width
PAD = 900                  # m of basemap around the AOI
TICK = 10000               # m between grid ticks
BOUNDARY = "#1f5fa8"
ATTRIB = "© OpenStreetMap contributors"
CONFIG_NAMES = {0: "UCPs only", 1: "S2 single date + S1 + UCPs", 2: "S2 median + IQR + S1 + UCPs",
                3: "PRISMA + S1 + UCPs", 4: "AlphaEarth + UCPs", 5: "TESSERA + UCPs"}
SHORT = {0: "UCPs only", 1: "S2 single date", 2: "S2 composite", 3: "PRISMA", 4: "AlphaEarth", 5: "TESSERA"}


def font(size):
    """rcParams with every text at one size (pt)."""
    return {"font.family": "Arial", "font.size": size, "axes.labelsize": size, "axes.titlesize": size,
            "xtick.labelsize": size, "ytick.labelsize": size, "legend.fontsize": size, "legend.title_fontsize": size,
            "axes.linewidth": 0.6, "hatch.linewidth": 0.4}


plt.rcParams.update(font(FS))


def row():
    """Height of one legend line (mm) at the current font size."""
    return 0.469 * plt.rcParams["font.size"]


def save_png(fig, path, tif=None):
    """Save a figure as PNG at 600 dpi (and as LZW TIFF, the format the journal prefers)."""
    fig.savefig(path, dpi=DPI)
    if tif:
        from PIL import Image
        Image.MAX_IMAGE_PIXELS = None
        Image.open(path).convert("RGB").save(tif, dpi=(DPI, DPI), compression="tiff_lzw")
    plt.close(fig)
    print("written", path)


def read_basemap(path, v, crs):
    """Local basemap (00_map_layers.py) warped to the view v = (left, right, bottom, top)."""
    w, h = 1400, round(1400 * (v[3] - v[2]) / (v[1] - v[0]))
    base = np.zeros((3, h, w), "uint8")
    with rasterio.open(path) as s:
        reproject(s.read(), base, src_transform=s.transform, src_crs=s.crs,
                  dst_transform=from_bounds(v[0], v[2], v[1], v[3], w, h), dst_crs=crs, resampling=Resampling.cubic)
    return np.moveaxis(base, 0, 2)


def map_context(cfg):
    """What every map of a city shares: grid, view, basemap and city boundary."""
    g, path = load_grid(cfg), cfg["paths"]["basemap"]
    l, b, r, t = gpd.read_file(cfg["paths"]["processed"] / "aoi.gpkg", layer="prisma_footprint").total_bounds
    v = (l - PAD, r + PAD, b - PAD, t + PAD)
    return dict(grid=g, view=v, basemap=path, base=read_basemap(path, v, g["crs"]),
                boundary=gpd.read_file(cfg["paths"]["boundary"]).to_crs(g["crs"]))


def widen(ctx, aspect):
    """Same context with the view widened east and west to width / height = aspect, kept inside the basemap."""
    v = ctx["view"]
    mid, half = (v[0] + v[1]) / 2, aspect * (v[3] - v[2]) / 2
    with rasterio.open(ctx["basemap"]) as s:
        l, _, r, _ = transform_bounds(s.crs, ctx["grid"]["crs"], *s.bounds)
    mid = np.clip(mid, l + half + 500, r - half - 500)
    v = (mid - half, mid + half, v[2], v[3])
    return dict(ctx, view=v, base=read_basemap(ctx["basemap"], v, ctx["grid"]["crs"]))


def lcz_style(classes):
    """Colormap and norm for LCZ codes (only the classes present)."""
    classes = sorted(int(c) for c in classes)
    cmap = ListedColormap([LCZ[c][2] for c in classes])
    return cmap, BoundaryNorm(np.r_[np.array(classes) - 0.5, classes[-1] + 0.5], len(classes)), classes


def new_figure(ctx, width, ncols, nrows, strip, left=5, right=1, top=1, bottom=5, gap=1.5):
    """Map panels in a figure of exact size (mm), with `strip` mm below for the legend. Returns the figure,
    the panel axes and an overlay axes in mm (origin lower left) for legend, scale bar and credit."""
    v = ctx["view"]
    w = (width - left - right - gap * (ncols - 1)) / ncols
    h = w * (v[3] - v[2]) / (v[1] - v[0])
    H = top + nrows * h + (nrows - 1) * gap + bottom + strip
    fig = plt.figure(figsize=(width / 25.4, H / 25.4))
    axes = [fig.add_axes([(left + (i % ncols) * (w + gap)) / width, (H - top - (i // ncols + 1) * h - (i // ncols) * gap) / H,
                          w / width, h / H]) for i in range(nrows * ncols)]
    ov = fig.add_axes([0, 0, 1, 1])
    ov.set(xlim=(0, width), ylim=(0, H))
    ov.axis("off")
    ov.patch.set_alpha(0)
    ctx["mm_per_km"] = w / (v[1] - v[0]) * 1000
    return fig, axes, ov


def panel(ax, arr, ctx, cmap, norm, label=None, letter=None, xlabels="bottom", ylabels="left"):
    """One map panel: basemap, raster, city boundary, UTM grid labels, label box and panel letter."""
    l, b, r, t = bounds(ctx["grid"])
    v = ctx["view"]
    ax.imshow(ctx["base"], extent=v, alpha=0.75, interpolation="bilinear", zorder=1)
    if arr is not None:
        ax.imshow(arr, extent=(l, r, b, t), cmap=cmap, norm=norm, interpolation="nearest", zorder=2)
    ctx["boundary"].boundary.plot(ax=ax, color="white", linewidth=1.8, alpha=0.8, zorder=4)
    ctx["boundary"].boundary.plot(ax=ax, color=BOUNDARY, linewidth=1.0, zorder=4)
    ax.set(xlim=v[:2], ylim=v[2:], xlabel="", ylabel="")
    fs = plt.rcParams["font.size"]
    edge = 0.78 * fs / ctx["mm_per_km"] * 1000           # half a label: labels stay away from the panel corners
    small = TICK / 1000 * ctx["mm_per_km"] < 1.8 * fs   # small panels: every second coordinate is labelled
    xt = (np.arange(np.ceil((v[0] + edge) / TICK), np.floor((v[1] - edge) / TICK) + 1) * TICK)[::2 if small else 1]
    yt = (np.arange(np.ceil((v[2] + edge) / TICK), np.floor((v[3] - edge) / TICK) + 1) * TICK)[::2 if small else 1]
    ax.set_xticks(xt, [f"{x:.0f}E" for x in xt])
    ax.set_yticks(yt, [f"{y:.0f}N" for y in yt], rotation=90, va="center")
    ax.tick_params(top=True, bottom=True, left=True, right=True, length=1.5, width=0.5, pad=1.2, direction="in",
                   labeltop=xlabels == "top", labelbottom=xlabels == "bottom",
                   labelleft=ylabels == "left", labelright=ylabels == "right")
    box = dict(facecolor="white", edgecolor="0.3", linewidth=0.5)
    if label:
        ax.text(0.012, 0.014, label, transform=ax.transAxes, va="bottom", zorder=5, bbox=dict(box, pad=1.6))
    if letter:
        ax.text(0.052, 0.945, letter, transform=ax.transAxes, va="center", ha="center", zorder=5,
                bbox=dict(box, boxstyle="circle,pad=0.22"))


def furniture(ov, ctx, x, y, km, credit, ha="left", arrow=13, text=ATTRIB):
    """Scale bar (true scale) at (x, y) mm, north arrow `arrow` mm to its right, small grey OSM credit at `credit`."""
    w = km * ctx["mm_per_km"]
    for i in range(2):
        ov.add_patch(Rectangle((x + i * w / 2, y), w / 2, 0.9, facecolor="black" if i == 0 else "white",
                               edgecolor="black", linewidth=0.5))
    for f, s in ((0, "0"), (0.5, f"{km / 2:g}"), (1, f"{km:g} km")):
        ov.text(x + f * w, y + 1.4, s, ha="center" if f < 1 else "left", va="bottom")
    nx = x + w + arrow
    for s, c in ((-1, "white"), (1, "black")):
        ov.add_patch(Polygon([(nx + s * 1.5, y - 0.6), (nx, y + 4), (nx, y + 0.5)], facecolor=c, edgecolor="black", lw=0.5))
    ov.text(nx + 2.2, y + 1.6, "N", va="center", fontweight="bold")
    ov.text(*credit, text, ha=ha, va="bottom", fontsize=0.75 * plt.rcParams["font.size"], color="0.6")


def legend(ov, x, top, handles, ncol):
    """Legend with its upper-left corner at (x, top) mm."""
    ov.add_artist(ov.legend(handles=handles, ncol=ncol, loc="upper left", bbox_to_anchor=(x, top),
                            bbox_transform=ov.transData, frameon=False, handlelength=1.6, handleheight=0.9,
                            handletextpad=0.5, columnspacing=1.1, labelspacing=0.35, borderpad=0, borderaxespad=0))


def patches(colors, labels, **kw):
    return [Patch(facecolor=c, edgecolor="0.4", linewidth=0.3, label=s, **kw) for c, s in zip(colors, labels)]


def lcz_legend(ov, groups, positions):
    """'Local climate zone' legend: built-up and land cover classes under their own heading, the top-left
    corner of each group at positions[i] mm. The main heading goes above the first group. Groups of more than 6 classes get two columns in the wide figure."""
    ov.text(positions[0][0], positions[0][1] + row() + 0.3, "Local climate zone", va="top", fontweight="bold")
    side_by_side = positions[0][1] == positions[1][1]
    for (name, classes), (x, top) in zip(groups, positions):
        ov.text(x, top, name, va="top")
        legend(ov, x, top - row() - 0.3, patches([LCZ[c][2] for c in classes], [lcz_label(c) for c in classes]),
               2 if side_by_side and len(classes) > 6 else 1)


def lcz_groups(classes):
    """Classes 1-10 = built-up, 11-17 (A-G) = land cover."""
    return [("Built-up classes", [c for c in classes if c <= 10]), ("Land cover classes", [c for c in classes if c > 10])]


def boundary_line():
    return Line2D([], [], color=BOUNDARY, lw=1.2, label="City boundary")


def single_map(arr, ctx, cmap, norm, handles, path, label=None, draw=None, ncol=2):
    """One-column map (84 mm) with the legend, scale bar and credit below. `draw(ax)` adds extra content."""
    rows = -(-len(handles) // ncol)
    strip = rows * row() + 8
    fig, (ax,), ov = new_figure(ctx, ONE_COL, 1, 1, strip)
    panel(ax, arr, ctx, cmap, norm, label)
    if draw:
        draw(ax)
    legend(ov, 5, strip - 0.5, handles, ncol)
    furniture(ov, ctx, 6, 1.4, 5, (ONE_COL - 1, 0.8), ha="right")
    save_png(fig, path)


@plt.rc_context(font(FS_FULL))
def lcz_map(arr, ctx, classes, k, path):
    """LCZ map of one config: full width, map on the left, legend on the right."""
    cmap, norm, classes = lcz_style(classes)
    side, m = 51, 6.5                                             # mm for the legend, for the coordinates
    fig, (ax,), ov = new_figure(ctx, FULL, 1, 1, 0, left=m, right=side, bottom=m)
    panel(ax, np.ma.masked_equal(arr, 0), ctx, cmap, norm, f"Config {k}: {SHORT[k]}")
    x, top, groups = FULL - side + 4, ov.get_ylim()[1] - 1 - row() - 0.3, lcz_groups(classes)
    top2 = top - (len(groups[0][1]) + 1) * row() - 3
    lcz_legend(ov, groups, [(x, top), (x, top2)])
    legend(ov, x, top2 - (len(groups[1][1]) + 1) * row() - 3, [boundary_line()], 1)
    furniture(ov, ctx, x, m + 6, 5, (x, m))
    save_png(fig, path)


def panel_height(classes, m=6.5, gap=1.5):
    """Legend strip and panel height (mm) of the six-panel configs figure, so other 2-column figures match it."""
    groups = lcz_groups(sorted(int(c) for c in classes))
    built2 = len(groups[0][1]) > 6                                # two legend columns for the built-up classes
    rows = max(-(-len(groups[0][1]) // (2 if built2 else 1)), len(groups[1][1]))
    strip = (rows + 2) * row() + 2
    return strip, (MAX_H - 0.5 - strip - 2 * m - 2 * gap) / 3     # as high as the page allows


@plt.rc_context(font(FS_FULL))
def lcz_panel(maps, ctx, classes, path, tif):
    """Full-width figure: LCZ maps of configs 0-5 (a-f), 3 rows x 2 columns, one legend below."""
    cmap, norm, classes = lcz_style(classes)
    groups, m, gap = lcz_groups(classes), 6.5, 1.5                # m = margin for the coordinates (mm)
    built2 = len(groups[0][1]) > 6
    strip, h = panel_height(classes, m, gap)
    ctx = widen(ctx, (FULL - 2 * m - gap) / 2 / h)
    fig, axes, ov = new_figure(ctx, FULL, 2, 3, strip, left=m, right=m, top=m, bottom=m, gap=gap)
    for i, (k, arr) in enumerate(maps.items()):
        r, c = divmod(i, 2)
        panel(axes[i], np.ma.masked_equal(arr, 0), ctx, cmap, norm, f"Config {k}: {SHORT[k]}", "abcdef"[i],
              {0: "top", 2: "bottom"}.get(r), ("left", "right")[c])
    top, x = strip - row() - 0.8, 134
    lcz_legend(ov, groups, [(m, top), (89 if built2 else 68, top)])
    legend(ov, x, top, [boundary_line()], 1)
    furniture(ov, ctx, x, top - 14, 10, (FULL - m, 2.6), ha="right", arrow=14, text="Basemap: " + ATTRIB)
    save_png(fig, path, tif)


def class_bar(ov, x, top, width, colors, labels, height=3):
    """Classed colour bar in mm: one cell per class, its label centred below the cell."""
    cw = width / len(colors)
    for i, (c, s) in enumerate(zip(colors, labels)):
        ov.add_patch(Rectangle((x + i * cw, top - height), cw, height, facecolor=c, edgecolor="0.3", linewidth=0.4))
        ov.text(x + (i + 0.5) * cw, top - height - 0.8, s, ha="center", va="top")


def reframe(ctx, height, aspect):
    """Same context with a view `height` m high (same centre) and width / height = aspect, kept inside the basemap."""
    v = ctx["view"]
    mid = (v[2] + v[3]) / 2
    return widen(dict(ctx, view=(v[0], v[1], mid - height / 2, mid + height / 2)), aspect)


# classes of the S2 composite QA maps: (bins, labels, heading of the colour bar)
S2_QA = [([-0.5, 0.5, 4.5, 9.5, 19.5, 39.5, 1e4], ["0", "1–4", "5–9", "10–19", "20–39", "≥ 40"],
          "Valid S2 observations, 2025"),
         (np.arange(-0.5, 13), [str(i) for i in range(13)], "Months with valid S2 data (of 12)")]


@plt.rc_context(font(FS_FULL))
def value_panel(rows, classes, path, tif=None, specs=S2_QA, min_obs=5, headings=False, cmap_name="viridis"):
    """Full-width figure of classed maps: one row per city, one column per spec, panels the size of the
    configs figure and all at one map scale. rows: list of (ctx, [array per column], flag or None, [panel labels]).
    One classed bar under each column (with its heading if `headings`); city boundary, flag hatch, scale bar
    and credit in one row at the bottom."""
    m, gap, ncol, nrow = 6.5, 1.5, len(specs), len(rows)
    _, h = panel_height(classes, m, gap)
    w = (FULL - 2 * m - gap * (ncol - 1)) / ncol
    height = max(c["view"][3] - c["view"][2] for c, *_ in rows)     # same scale in every row
    ctxs = [reframe(c, height, w / h) for c, *_ in rows]
    head = row() + 0.5 if headings else 0
    strip = 18.5 + head
    # x coordinates on top of the first row and below the last (each city has its own eastings)
    fig, axes, ov = new_figure(ctxs[0], FULL, ncol, nrow, strip, left=m, right=m, top=m,
                               bottom=m if nrow > 1 else gap, gap=gap)
    for c in ctxs[1:]:
        c["mm_per_km"] = ctxs[0]["mm_per_km"]
    styles = []
    for bins, labels, _ in specs:
        cols = [plt.get_cmap(cmap_name)(v) for v in np.linspace(0.1, 0.95, len(labels))]
        styles.append((cols, ListedColormap(cols), BoundaryNorm(bins, len(labels))))
    flagged = False
    for r, (ctx, (_, arrays, flag, labels)) in enumerate(zip(ctxs, rows)):
        l, b, rr, t = bounds(ctx["grid"])
        for c, arr in enumerate(arrays):
            i = r * ncol + c
            panel(axes[i], np.ma.masked_invalid(arr), ctx, *styles[c][1:], labels[c], "abcdefgh"[i],
                  "top" if r == 0 else "bottom" if r == nrow - 1 else None,
                  ("left", "right")[c % 2])
            if flag is not None:
                flagged = True
                if flag.any():
                    axes[i].contourf(np.flipud(flag.astype(float)), levels=[0.5, 1.5], colors="none",
                                     hatches=["////"], extent=(l, rr, b, t), zorder=3)
    for c, (_, labels, heading) in enumerate(specs):
        x = m + c * (w + gap)
        if headings:
            ov.text(x, strip - 0.3, heading, va="top")
        class_bar(ov, x, strip - 1.5 - head, w, styles[c][0], labels)
    hs = [boundary_line()] + ([Patch(facecolor="none", edgecolor="0.2", hatch="////", label=f"< {min_obs} obs.")]
                              if flagged else [])
    legend(ov, m, 6.6, hs, len(hs))
    furniture(ov, ctxs[0], 68, 1.4, 10, (FULL - m, 0.8), ha="right", arrow=18, text="Basemap: " + ATTRIB)
    save_png(fig, path, tif)


@plt.rc_context(font(FS_FULL))
def snr_plot(wl, snr, kept, remove_nm, path):
    """SNR per band against wavelength, removed bands and ranges marked."""
    fig, ax = plt.subplots(figsize=(FULL / 25.4, 62 / 25.4))
    for lo, hi in remove_nm:
        ax.axvspan(lo, hi, color="0.88", zorder=0)
    ax.scatter(wl[kept], snr[kept], s=6, color="#1f5fa8", label="Kept", zorder=2)
    ax.scatter(wl[~kept], snr[~kept], s=9, marker="x", linewidth=0.8, color="#d10000", label="Removed", zorder=2)
    ax.set(xlabel="Wavelength (nm)", ylabel="SNR (mean / standard deviation)")
    ax.margins(x=0.01)
    ax.legend(frameon=False)
    fig.tight_layout(pad=0.3)
    save_png(fig, path)


def fold_map(blocks, ctx, path):
    """2 km blocks coloured by outer fold (blocks: DataFrame with x0, y0, size, fold)."""
    colors = ["#0072b2", "#e69f00", "#009e73", "#f0e442", "#cc79a7"]          # Okabe-Ito, colour-blind safe

    def draw(ax):
        for b in blocks.itertuples():
            ax.add_patch(Rectangle((b.x0, b.y0), b.size, b.size, facecolor=colors[b.fold], alpha=0.75,
                                   edgecolor="0.2", linewidth=0.3, zorder=3))
    h = patches(colors, [f"Fold {i + 1}" for i in range(5)], alpha=0.75) + [boundary_line()]
    single_map(None, ctx, None, None, h, path, draw=draw, ncol=3)
