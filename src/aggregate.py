"""Aggregation rules from native resolution to the 30 m grid. NaN = missing, never 0."""
import numpy as np

from src.grid import to_grid


def area_mean(a, tr, crs, g):
    """Area-weighted mean of valid values (S2, SVF, BSF source, embeddings)."""
    return to_grid(a, tr, crs, g)


def mean_over_positive(a, tr, crs, g):
    """BH / TCH: mean over pixels > 0; 0 where the cell has no building / canopy; NaN where no data."""
    pos = np.where(np.isnan(a), np.nan, (a > 0).astype("float32"))
    val = np.where(np.isnan(a), np.nan, np.where(a > 0, a, 0)).astype("float32")
    frac, mean = to_grid(pos, tr, crs, g), to_grid(val, tr, crs, g)
    with np.errstate(invalid="ignore", divide="ignore"):
        out = np.where(frac > 0, mean / frac, 0).astype("float32")
    out[np.isnan(frac)] = np.nan
    return out, frac


def class_share(a, code, tr, crs, g):
    """ISF: share of source pixels equal to `code` in each cell (WorldCover 0 = no data)."""
    ind = np.where(np.isnan(a) | (a == 0), np.nan, (a == code).astype("float32"))
    return to_grid(ind, tr, crs, g)


def s1_db(lin, tr, crs, g):
    """S1: average in linear power, then convert to dB."""
    m = to_grid(lin, tr, crs, g)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(m > 0, 10 * np.log10(m), np.nan).astype("float32")


def renorm_unit(e):
    """AlphaEarth: rescale each cell's embedding vector [b, r, c] to unit length."""
    n = np.sqrt(np.nansum(e ** 2, axis=0, keepdims=True))
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(n > 0, e / n, np.nan).astype("float32")


def tessera_dequantise(q, scales):
    """TESSERA: int8 embedding [b, r, c] x per-pixel scale [r, c] -> float."""
    return (q.astype("float32") * scales.astype("float32")[None]).astype("float32")
