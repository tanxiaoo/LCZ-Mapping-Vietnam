"""PRISMA to Sentinel-2 co-registration with GeFolki, ported from the original notebooks
(Research/PRISMA_S2_Processing_<city>/2 - PRISMA_S2_coregistration*.ipynb, A. Vavassori and E. Capizzi, GEOLab):
  1. PRISMA L2D cubes read from the .he5 as they are (DN -> reflectance with L2Scale min/max; DN 0 stays 0).
     The L2D array is already on the 30 m grid of the S2 reference (same origin and size).
  2. Reference: S2 L2A red band at 20 m, resampled bilinear to 30 m.
  3. EFolki(S2 red, PRISMA red at 664.89 nm), both multiplied by the PRISMA mask (red > 0), with
     iteration 4, radius [100, 100], rank 4, levels 5 -> displacement field (u, v) in pixels.
  4. wrapData(band, u, v) on every VNIR and SWIR band; output = each cube reversed (ascending wavelength,
     empty bands at the end of VNIR and at the start of SWIR), VNIR then SWIR: 239 float32 bands."""
import h5py
import numpy as np
import rasterio
from rasterio.crs import CRS
from rasterio.enums import Resampling
from rasterio.transform import Affine
from rasterio.warp import reproject

from src.gefolki import EFolki, wrapData

CUBE = "HDFEOS/SWATHS/PRS_L2D_HCO/Data Fields/{}_Cube"


class he5_cube:
    """One detector cube in its stored order: DN kept as uint16 (memory), reflectance per band as in the notebook
    (refl = min + DN (max - min) / 65535, so DN 0 -> 0); also the band wavelengths."""
    def __init__(self, he5, det):
        with h5py.File(he5, "r") as f:
            self.lo, self.hi = f.attrs[f"L2Scale{det.title()}Min"], f.attrs[f"L2Scale{det.title()}Max"]
            self.wl = np.array(f.attrs[f"List_Cw_{det.title()}"])
            self.dn = np.ascontiguousarray(np.moveaxis(f[CUBE.format(det.upper())][:], 1, 0))  # (bands, rows, cols)
        self.shape = self.dn.shape

    def __getitem__(self, i):
        return (self.lo + self.dn[i].astype("float64") * (self.hi - self.lo) / 65535.0).astype("float32")


def s2_reference_from_10m(path, g):
    """S2 red at 30 m on the grid: the 10 m GEE export (snapped to the grid) averaged to 20 m (as the L2A
    20 m product used by the notebooks), then resampled bilinear to 30 m (as in the notebooks)."""
    with rasterio.open(path) as s:
        a = s.read(1).astype("float32")
        a[a == s.nodata] = np.nan
        tr, crs = s.transform, s.crs
    t30 = Affine(*g["transform"])
    t20 = Affine(20, 0, t30.c, 0, -20, t30.f)
    h20, w20 = int(np.ceil(g["height"] * 1.5)), int(np.ceil(g["width"] * 1.5))
    a20 = np.full((h20, w20), np.nan, "float32")
    reproject(a, a20, src_transform=tr, src_crs=crs, dst_transform=t20, dst_crs=crs, src_nodata=np.nan,
              dst_nodata=np.nan, resampling=Resampling.average)
    out = np.zeros((g["height"], g["width"]), "float32")
    reproject(np.nan_to_num(a20), out, src_transform=t20, src_crs=crs, dst_transform=t30, dst_crs=crs,
              resampling=Resampling.bilinear)
    return out


def displacement(s2_red, pr_red, p):
    """GeFolki displacement field (u, v) that moves PRISMA onto S2, as in the notebook."""
    mask = pr_red > 0
    return EFolki(s2_red * mask, pr_red * mask, iteration=p["iteration"], radius=p["radius"], rank=p["rank"],
                  levels=p["levels"])


def flow_stats(u, v, mask):
    """Mean, std and median of u and v over the mask (pixels)."""
    return {f"{n}_{s}": float(f(x[mask])) for n, x in (("u", u), ("v", v))
            for s, f in (("mean", np.mean), ("std", np.std), ("median", np.median))}


def coregister(he5, s2_red, g, out_tif, p, log=print):
    """Estimate (u, v) on the red band, warp every band, write the 239-band cube on the grid.
    Returns the flow statistics before (u, v) and after (GeFolki re-run on the warped red band)."""
    vn = he5_cube(he5, "VNIR")
    wl_vn = vn.wl
    ired = int(np.argmin(np.abs(wl_vn - p["band_nm"])))
    log(f"  PRISMA red band: {wl_vn[ired]:.2f} nm (VNIR cube index {ired})")
    assert vn.shape[1:] == (g["height"], g["width"]), f"L2D cube {vn.shape[1:]} is not the grid shape"
    log("  GeFolki: estimating the displacement field ...")
    u, v = displacement(s2_red, vn[ired], p)
    red_w = wrapData(vn[ired], u, v)
    mask = red_w > 0
    before = flow_stats(u, v, mask)
    log("  GeFolki: check on the co-registered red band ...")
    uc, vc = displacement(s2_red, red_w, p)
    after = flow_stats(uc, vc, mask)
    with h5py.File(he5, "r") as f:
        n_sw = len(f.attrs["List_Cw_Swir"])
    prof = dict(driver="GTiff", width=g["width"], height=g["height"], count=vn.shape[0] + n_sw, dtype="float32",
                crs=CRS.from_user_input(g["crs"]), transform=Affine(*g["transform"]), compress="deflate",
                tiled=True, predictor=3, BIGTIFF="IF_SAFER")
    with rasterio.open(out_tif, "w", **prof) as dst:
        k = 1
        for det in ("VNIR", "SWIR"):
            cube = vn if det == "VNIR" else he5_cube(he5, "SWIR")
            assert det == "VNIR" or k + cube.shape[0] - 1 == prof["count"]
            for i in range(cube.shape[0] - 1, -1, -1):            # each cube reversed, as np.flip in the notebook
                dst.write(wrapData(cube[i], u, v).astype("float32"), k)
                k += 1
            cube = None
            log(f"  {det} written")
    return before, after, (u, v)
