"""Accuracy: OA, macro-F1, per-class P/R/F1 (pixel-based and polygon-balanced), block bootstrap CIs."""
import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support


def polygon_weights(pid):
    """Polygon-balanced weight: 1 / number of valid test pixels in the pixel's polygon."""
    _, inv, cnt = np.unique(pid, return_inverse=True, return_counts=True)
    return 1.0 / cnt[inv]


def scores(y, p, classes, w=None):
    """Flat dict: OA, macro_F1, P_<c>, R_<c>, F1_<c> (w = sample weights or None)."""
    w = np.ones(len(y)) if w is None else w
    P, R, F, S = precision_recall_fscore_support(y, p, labels=classes, sample_weight=w, zero_division=0)
    absent = S == 0                       # class not in this (bootstrap) sample: NaN, not 0
    P, R, F = (np.where(absent, np.nan, v) for v in (P, R, F))
    d = {"OA": float(np.sum(w * (y == p)) / np.sum(w)), "macro_F1": float(np.nanmean(F))}
    for c, a, b, f in zip(classes, P, R, F):
        d[f"P_{c}"], d[f"R_{c}"], d[f"F1_{c}"] = a, b, f
    return d


def boot_counts(block, n_rep, seed):
    """Block bootstrap draws: [n_rep, n_blocks] times each block is drawn (drawn once, reused)."""
    ub = np.unique(block)
    rng = np.random.default_rng(seed)
    return ub, np.stack([np.bincount(rng.integers(0, len(ub), len(ub)), minlength=len(ub))
                         for _ in range(n_rep)])


def boot_scores(y, p, block, classes, counts, ub, w=None):
    """Scores on each bootstrap replicate: a pixel's weight is multiplied by its block's count."""
    w = np.ones(len(y)) if w is None else w
    bi = np.searchsorted(ub, block)
    return pd.DataFrame([scores(y, p, classes, w * c[bi]) for c in counts])


def with_ci(point, reps):
    """Table: metric, value, 95% CI low/high (percentile)."""
    lo, hi = reps.quantile(0.025), reps.quantile(0.975)
    return pd.DataFrame({"metric": list(point), "value": list(point.values()),
                         "ci_low": lo[list(point)].values, "ci_high": hi[list(point)].values})


def assess(y, p, block, pid, classes, counts, ub):
    """Pixel-based and polygon-balanced scores with block-bootstrap CIs; also returns the replicates."""
    out, reps = {}, {}
    for kind, w in (("pixel", None), ("polygon", polygon_weights(pid))):
        r = boot_scores(y, p, block, classes, counts, ub, w)
        out[kind], reps[kind] = with_ci(scores(y, p, classes, w), r), r
    return out, reps


def diff_ci(full, reduced, full_reps, reduced_reps):
    """Drop (full - reduced) with a paired 95% CI from the same bootstrap replicates."""
    d = full.set_index("metric")["value"] - reduced.set_index("metric")["value"]
    dr = full_reps - reduced_reps
    return pd.DataFrame({"metric": d.index, "drop": d.values,
                         "ci_low": dr.quantile(0.025)[d.index].values,
                         "ci_high": dr.quantile(0.975)[d.index].values})


def confusion(y, p, classes, w=None):
    """Confusion matrix (rows = reference, columns = predicted) as a DataFrame. w = sample weights or None
    (pixel counts); with w = polygon_weights(pid) every polygon sums to 1 (polygon-balanced)."""
    return pd.DataFrame(confusion_matrix(y, p, labels=classes, sample_weight=w), index=classes, columns=classes)
