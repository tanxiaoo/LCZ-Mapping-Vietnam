"""2 km blocks, spatial folds, fold check and the 50-pixel training sample."""
import numpy as np
import pandas as pd


def block_ids(x, y, size, x0, y0):
    """Block key 'ix_iy' of points, blocks anchored at (x0, y0) = grid lower-left corner."""
    ix = np.floor((np.asarray(x) - x0) / size).astype(int)
    iy = np.floor((np.asarray(y) - y0) / size).astype(int)
    return np.char.add(np.char.add(ix.astype(str), "_"), iy.astype(str))


def assign_folds(B, P, k, rng):
    """Greedy stratified assignment of blocks to k folds, rarest classes first.
    B: blocks x classes polygon counts; P: pixels per block."""
    present = B > 0
    nb_class = present.sum(0)
    rar = np.where(present, nb_class[None, :], 10 ** 9).min(1)
    order = np.lexsort((rng.random(len(B)), -B.sum(1), rar))
    w = 1.0 / np.maximum(nb_class, 1)
    cnt, pix, target = np.zeros((k, B.shape[1])), np.zeros(k), P.sum() / k
    fold = np.empty(len(B), int)
    for b in order:
        cls = present[b]
        cost = (cnt[:, cls] * w[cls]).sum(1) + 0.5 * pix / target + 1e-6 * rng.random(k)
        f = int(np.argmin(cost))
        fold[b], cnt[f, cls], pix[f] = f, cnt[f, cls] + 1, pix[f] + P[b]
    return fold


def evaluate(fold, B, BP, P, k):
    """Missing class x fold cells, class pixel-share MAD and fold pixel CV of an assignment."""
    polys = np.vstack([B[fold == f].sum(0) for f in range(k)])
    pixc = np.vstack([BP[fold == f].sum(0) for f in range(k)])
    pix = np.array([P[fold == f].sum() for f in range(k)])
    share = pixc / np.maximum(pixc.sum(0, keepdims=True), 1)
    return dict(missing=int((polys == 0).sum()), mad=float(np.abs(share - 1 / k).mean()),
                pix_cv=float(pix.std() / pix.mean()), polys=polys, pixc=pixc)


def make_folds(poly, k, n_seeds, seed):
    """poly: DataFrame with block, lcz, pixels per polygon. Tries n_seeds tie-break seeds (drawn
    from seed) and keeps the best by (missing, MAD, pixel CV). Returns fold per polygon, summary."""
    classes = np.sort(poly.lcz.unique())
    ub, inv = np.unique(poly.block, return_inverse=True)
    ci = np.searchsorted(classes, poly.lcz)
    B, BP = np.zeros((len(ub), len(classes)), int), np.zeros((len(ub), len(classes)), int)
    np.add.at(B, (inv, ci), 1)
    np.add.at(BP, (inv, ci), poly.pixels.values)
    P = BP.sum(1)
    best, n_ok = None, 0
    for s in np.random.default_rng(seed).integers(0, 2 ** 31, n_seeds):
        fold = assign_folds(B, P, k, np.random.default_rng(s))
        e = evaluate(fold, B, BP, P, k)
        n_ok += e["missing"] == 0
        key = (e["missing"], e["mad"], e["pix_cv"])
        if best is None or key < best[0]:
            best = (key, fold, e)
    key, fold, e = best
    info = dict(blocks=len(ub), seeds_all_classes=f"{n_ok}/{n_seeds}", missing=key[0],
                class_share_mad=key[1], fold_pixel_cv=key[2], polys=e["polys"], pixc=e["pixc"],
                classes=classes)
    return fold[inv], info


def fold_check(info):
    """Table of polygons per class and fold; asserts every class is in every fold."""
    t = pd.DataFrame(info["polys"].T, index=info["classes"],
                     columns=[f"fold {i + 1}" for i in range(info["polys"].shape[0])])
    if info["missing"]:
        bad = t.index[(t == 0).any(axis=1)].tolist()
        raise SystemExit(f"fold check failed: class(es) {bad} missing from a fold\n{t}\n"
                         "Add polygons of these classes (reference/added/) and rerun 05 and 06.")
    return t


def sample_pixels(pid, n, seed):
    """Indices of up to n random pixels per polygon (all if fewer); pid = polygon of each pixel."""
    rng = np.random.default_rng(seed)
    idx = []
    for p in np.unique(pid):
        i = np.flatnonzero(pid == p)
        idx.append(i if len(i) <= n else rng.choice(i, n, replace=False))
    return np.sort(np.concatenate(idx))
