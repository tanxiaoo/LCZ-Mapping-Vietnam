"""Build the 30 m grid from the co-registered PRISMA TIF (paths.grid_tif); write grid.json and the AOI for GEE.
The grid and AOI stay those of grid_tif even if the PRISMA features (paths.prisma_tif) are co-registered again."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import src  # first: clears a conflicting PROJ/GDAL install from the environment
import numpy as np
import rasterio
from scipy.ndimage import binary_erosion

from src.grid import bounds, make_grid, save_area, write_aoi_json
from src.io import city_arg

cfg = city_arg()
out = cfg["paths"]["processed"]
g = make_grid(cfg["paths"]["grid_tif"], cfg["crs"], out / "grid.json")
l, b, r, t = bounds(g)
print(f"grid {g['width']} x {g['height']} px of 30 m, origin ({l}, {t}), from {g['source']}")

# Grid rectangle in the grid CRS, for the GEE scripts (paste into the CITY block)
print(f"GEE: aoi = ee.Geometry.Rectangle([{l}, {b}, {r}, {t}], 'EPSG:32648', false);")
print(f"GEE: crsTransform10 = [10, 0, {l}, 0, -10, {t}]")

# AOI (also for QGIS): PRISMA scene (pixels with data in at least one band) minus its dark border; and the grid rectangle
with rasterio.open(cfg["paths"]["grid_tif"]) as src_:
    foot = np.zeros((g["height"], g["width"]), bool)
    for i in src_.indexes:
        a = src_.read(i)
        foot |= np.isfinite(a) & (a != 0)
aoi_mask = binary_erosion(foot, iterations=cfg["aoi_trim_px"])
save_area(aoi_mask, g, out / "aoi.gpkg", "prisma_footprint")
save_area(np.ones_like(foot), g, out / "aoi.gpkg", "grid_extent")
print(f"aoi.gpkg: AOI {aoi_mask.sum() * 9e-4:.1f} km2, {cfg['aoi_trim_px']} px border removed ({1 - aoi_mask.sum() / foot.sum():.2%} of the scene)")

# aoi.json: grid rectangle + the 4 AOI corners (UTM and lon/lat)
c = write_aoi_json(cfg, g)["aoi_corners"]
print(f"aoi.json: AOI corners ({c['order']}), IoU with footprint {c['iou_with_footprint']}: {c['lonlat_wgs84']}")
