"""PRISMA bands: wavelengths, TIF vs .he5 check, SNR, band removal and PCA regions (all by wavelength)."""
import h5py
import numpy as np
import pandas as pd
import rasterio

CUBE = "HDFEOS/SWATHS/PRS_L2D_HCO/Data Fields/{}_Cube"


def he5_bands(he5):
    """All 239 L2D bands in 'VNIR ascending, then SWIR ascending' order (the order of the old
    co-registration code), with the detector, the index in its cube, wavelength and flag."""
    rows = []
    with h5py.File(he5, "r") as f:
        for det in ("Vnir", "Swir"):
            cw, fl = np.array(f.attrs[f"List_Cw_{det}"]), np.array(f.attrs[f"List_Cw_{det}_Flags"])
            for i in np.argsort(np.where(cw == 0, -1, cw), kind="stable"):    # empties first
                rows.append(dict(detector=det.upper(), cube_idx=int(i), wavelength=float(cw[i]),
                                 flag=int(fl[i])))
    df = pd.DataFrame(rows)
    df["blank"] = (df.wavelength == 0) | (df.flag == 0)
    return df


def he5_reflectance(he5, det, idx=None, step=1):
    """Reflectance [b, r, c] of one detector cube (DN scaled with L2ScaleMin/Max)."""
    with h5py.File(he5, "r") as f:
        lo, hi = f.attrs[f"L2Scale{det.title()}Min"], f.attrs[f"L2Scale{det.title()}Max"]
        d = f[CUBE.format(det.upper())]
        cube = d[::step, :, ::step] if idx is None else d[::step, sorted(idx), ::step]
    cube = np.moveaxis(cube, 1, 0).astype("float32")
    r = lo + cube * (hi - lo) / 65535.0
    r[cube == 0] = np.nan
    return r


def he5_mean_spectrum(he5, bands, step=4):
    """Mean reflectance of each band in `bands` order (subsampled every `step` pixels)."""
    m = {}
    for det in ("VNIR", "SWIR"):
        r = he5_reflectance(he5, det, step=step)
        for i in range(r.shape[0]):
            m[(det, i)] = np.nanmean(r[i]) if np.isfinite(r[i]).any() else 0.0
    return np.array([m[(d, i)] for d, i in zip(bands.detector, bands.cube_idx)])


def tif_mean_spectrum(tif, step=4):
    """Mean of each TIF band (decimated read), plus band descriptions and count."""
    with rasterio.open(tif) as src:
        h, w = src.height // step, src.width // step
        a = src.read(out_shape=(src.count, h, w), masked=True).astype("float32").filled(np.nan)
        a[a == 0] = np.nan
        desc = list(src.descriptions)
    with np.errstate(all="ignore"):
        return np.nan_to_num(np.nanmean(a, axis=(1, 2))), desc


def check_tif_vs_he5(tif, he5):
    """Match the TIF bands to .he5 wavelengths. Tries the candidate orders and keeps the one
    whose mean spectrum correlates best with the TIF. Reports, never stops."""
    bands = he5_bands(he5)
    hs = he5_mean_spectrum(he5, bands)
    ts, desc = tif_mean_spectrum(tif)
    n = len(ts)
    nonempty = bands[~bands.blank]                       # keeps the .he5 row index
    raw = bands.sort_values(["detector", "cube_idx"], ascending=[False, True])   # cube order
    rev = bands.sort_values(["detector", "cube_idx"], ascending=[False, False])  # each cube reversed
    cands = {"239, VNIR asc + SWIR asc (empty bands first)": bands,
             "239, each cube reversed (VNIR asc + 3 empty, 2 empty + SWIR asc)": rev,
             "239, raw cube order (VNIR desc + SWIR desc)": raw,
             "239, sorted by wavelength": bands.sort_values("wavelength", kind="stable"),
             "234 non-empty, VNIR asc + SWIR asc": nonempty,
             "234 non-empty, sorted by wavelength": nonempty.sort_values("wavelength", kind="stable")}
    res = []
    for name, c in cands.items():
        if len(c) != n:
            res.append(dict(order=name, n_bands=len(c), r=np.nan))
            continue
        s = hs[c.index.values]
        ok = (s > 0) & (ts > 0)
        res.append(dict(order=name, n_bands=len(c), r=float(np.corrcoef(s[ok], ts[ok])[0, 1])))
    res = pd.DataFrame(res)
    best = res.dropna().sort_values("r", ascending=False)
    if best.empty:
        return None, res, n, desc
    tbl = cands[best.iloc[0]["order"]].reset_index(drop=True).copy()
    tbl.insert(0, "tif_band", np.arange(1, n + 1))
    tbl["tif_mean"], tbl["tif_desc"] = ts, desc
    return tbl, res, n, desc


def snr_homogeneous(he5, bands, win=5, frac=0.01, ref_nm=650):
    """SNR per band = median(mean / std) over the `frac` most homogeneous win x win land windows,
    chosen by the lowest coefficient of variation in the band nearest `ref_nm`. Water windows
    (NDWI > 0) are left out: they are the most uniform at 650 nm but almost black in the SWIR."""
    cubes = {d: he5_reflectance(he5, d) for d in ("VNIR", "SWIR")}
    r, c = cubes["VNIR"].shape[1:]
    R, C = r // win * win, c // win * win

    def blocks(x):   # [r, c] -> [n_windows, win*win]
        return x[:R, :C].reshape(R // win, win, C // win, win).swapaxes(1, 2).reshape(-1, win * win)

    ok = bands[~bands.blank]

    def near(nm):    # windows of the band nearest nm
        b = ok.iloc[(ok.wavelength - nm).abs().argmin()]
        return blocks(cubes[b.detector][b.cube_idx])

    rb = near(ref_nm)
    with np.errstate(all="ignore"):
        cv = np.nanstd(rb, 1) / np.nanmean(rb, 1)
        green, nir = np.nanmean(near(560), 1), np.nanmean(near(860), 1)
        land = (green - nir) / (green + nir) <= 0                # NaN -> False
    cv[~np.isfinite(cv) | np.isnan(rb).any(1) | ~land] = np.inf
    sel = np.argsort(cv)[: max(1, int(frac * np.isfinite(cv).sum()))]
    snr = []
    for d, i, e in zip(bands.detector, bands.cube_idx, bands.blank):
        if e:
            snr.append(np.nan)
            continue
        b = blocks(cubes[d][i])[sel]
        with np.errstate(all="ignore"):
            snr.append(float(np.nanmedian(np.nanmean(b, 1) / np.nanstd(b, 1))))
    return np.array(snr), len(sel)


def kept_mask(wavelength, blank, remove_nm):
    """True for bands kept: not empty and outside every removed wavelength range (inclusive)."""
    w = np.asarray(wavelength)
    drop = np.asarray(blank).copy()
    for lo, hi in remove_nm:
        drop |= (w >= lo - 0.005) & (w <= hi + 0.005)
    return ~drop


def region_of(wavelength, regions):
    """PCA region name of each wavelength ([lo, hi) in nm), None outside every region."""
    return [next((k for k, (lo, hi) in regions.items() if lo <= w < hi), None) for w in wavelength]
