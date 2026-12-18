"""PCA + RF pipeline, nested spatial CV, final model and map prediction."""
import numpy as np
import pandas as pd
import rasterio
from sklearn.compose import ColumnTransformer
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GridSearchCV, LeaveOneGroupOut
from sklearn.pipeline import Pipeline

# Processed layers (data/processed/<city>/<layer>.tif) and the configs built from them
LAYERS = ["ucp", "s2_single", "s2_comp", "s1", "prisma", "alphaearth", "tessera"]
CONFIGS = {0: ["ucp"], 1: ["s2_single", "s1", "ucp"], 2: ["s2_comp", "s1", "ucp"],
           3: ["prisma", "s1", "ucp"], 4: ["alphaearth", "ucp"], 5: ["tessera", "ucp"]}
PCA_GROUPS = ["VIS", "NIR", "SWIR1", "SWIR2"]          # PRISMA regions, one PCA each
DROP_GROUPS = ["VIS", "NIR", "SWIR1", "SWIR2", "S1", "UCP"]


def band_groups(layer, names):
    """Group of each band: PRISMA region (from the band name 'REGION_wavelength') or the layer."""
    if layer == "prisma":
        return [n.split("_")[0] for n in names]
    return [{"ucp": "UCP", "s1": "S1"}.get(layer, layer.upper())] * len(names)


def layer_names(cfg, layer):
    """Band names of a processed layer."""
    with rasterio.open(cfg["paths"]["processed"] / f"{layer}.tif") as s:
        return list(s.descriptions)


def load_xy(cfg, layers, drop=None):
    """Feature matrix of the valid reference pixels for a list of layers, minus the group `drop`.
    Returns X, groups, (layer, band index) per column, and the pixel table."""
    proc = cfg["paths"]["processed"]
    px = pd.read_parquet(proc / "ref_pixels.parquet")
    X, groups, cols = [], [], []
    for l in layers:
        names = layer_names(cfg, l)
        gr = np.array(band_groups(l, names))
        keep = np.flatnonzero(gr != drop)
        X.append(np.load(proc / f"ref_{l}.npy")[:, keep])
        groups += list(gr[keep])
        cols += [(l, i) for i in keep]
    return np.hstack(X), groups, cols, px


def build_pipeline(groups, cfg):
    """PCA (99% variance) per PRISMA region on its columns, other columns passed through, then RF."""
    groups = np.asarray(groups)
    steps = [(g, PCA(cfg["prisma"]["pca_variance"], svd_solver="full"), np.flatnonzero(groups == g))
             for g in PCA_GROUPS if (groups == g).any()]
    rest = np.flatnonzero(~np.isin(groups, PCA_GROUPS))
    if len(rest):
        steps.append(("rest", "passthrough", rest))
    rf = RandomForestClassifier(n_estimators=cfg["rf"]["n_estimators"], class_weight=cfg["rf"]["class_weight"],
                                random_state=cfg["seed"], n_jobs=-1)
    return Pipeline([("prep", ColumnTransformer(steps)), ("rf", rf)])


def _search(groups, cfg):
    """Grid search over the RF grid, scored by macro-F1, leave-one-fold-out."""
    grid = {f"rf__{k}": v for k, v in cfg["rf"]["grid"].items()}
    return GridSearchCV(build_pipeline(groups, cfg), grid, scoring="f1_macro", cv=LeaveOneGroupOut(),
                        n_jobs=1, refit=True)


def pcs_kept(pipe):
    """Number of PCs kept per PRISMA region in a fitted pipeline."""
    tr = pipe.named_steps["prep"].named_transformers_
    return {g: int(tr[g].n_components_) for g in PCA_GROUPS if g in tr}


def nested_cv(X, y, fold, train, groups, cfg, log=print):
    """Outer: each fold tested once on all its valid pixels; inner: tuning on the sampled pixels
    of the 4 other folds. Returns out-of-fold predictions and a per-fold table."""
    pred, rows = np.zeros(len(y), y.dtype), []
    for f in np.unique(fold):
        tr, te = train & (fold != f), fold == f
        gs = _search(groups, cfg).fit(X[tr], y[tr], groups=fold[tr])
        pred[te] = gs.predict(X[te])
        rows.append(dict(fold=int(f) + 1, **{k.replace("rf__", ""): v for k, v in gs.best_params_.items()},
                         inner_macro_f1=gs.best_score_, **pcs_kept(gs.best_estimator_)))
        log(f"  fold {f + 1}: {rows[-1]}")
    return pred, pd.DataFrame(rows)


def fit_final(X, y, fold, train, groups, cfg):
    """Tune with the same 5 spatial folds, then refit on all sampled pixels."""
    gs = _search(groups, cfg).fit(X[train], y[train], groups=fold[train])
    return gs.best_estimator_, gs.best_params_


def predict_map(model, paths, band_idx, grid, rows=256):
    """Predict the whole grid in row chunks; 0 (nodata) where any input is missing."""
    out = np.zeros((grid["height"], grid["width"]), "uint8")
    srcs = [rasterio.open(p) for p in paths]
    for r0 in range(0, grid["height"], rows):
        win = rasterio.windows.Window(0, r0, grid["width"], min(rows, grid["height"] - r0))
        a = np.concatenate([s.read([i + 1 for i in idx], window=win).astype("float32")
                            for s, idx in zip(srcs, band_idx)])
        X = a.reshape(a.shape[0], -1).T
        ok = np.isfinite(X).all(1)
        p = np.zeros(len(X), "uint8")
        if ok.any():
            p[ok] = model.predict(X[ok])
        out[r0:r0 + win.height] = p.reshape(win.height, -1)
    for s in srcs:
        s.close()
    return out
