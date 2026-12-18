"""The 30 m PRISMA grid: build it, reproject and align layers onto it."""
import json

import numpy as np
import rasterio
from rasterio.crs import CRS
from rasterio.enums import Resampling
from rasterio.transform import Affine
from rasterio.warp import reproject
from rasterio.windows import from_bounds


def make_grid(prisma_tif, crs, out_json):
    """Take CRS, transform and shape from the co-registered PRISMA TIF; save grid.json."""
    with rasterio.open(prisma_tif) as src:
        if src.crs and src.crs.to_epsg() not in (None, CRS.from_user_input(crs).to_epsg()):
            raise ValueError(f"PRISMA CRS {src.crs} is not {crs}")
        g = dict(crs=crs, transform=list(src.transform)[:6], width=src.width, height=src.height,
                 source=str(prisma_tif.name))
    json.dump(g, open(out_json, "w"), indent=2)
    return g


def load_grid(cfg):
    """Read grid.json of the city."""
    return json.load(open(cfg["paths"]["processed"] / "grid.json"))


def profile(g):
    """Rasterio profile of the grid."""
    return dict(driver="GTiff", crs=CRS.from_user_input(g["crs"]), transform=Affine(*g["transform"]),
                width=g["width"], height=g["height"], count=1, dtype="float32", nodata=np.nan)


def bounds(g):
    """(left, bottom, right, top) of the grid."""
    t = Affine(*g["transform"])
    return t.c, t.f + t.e * g["height"], t.c + t.a * g["width"], t.f


def to_grid(arr, src_transform, src_crs, g, how="average"):
    """Reproject a [b, r, c] float array (NaN = nodata) onto the grid.
    'average' is area-weighted over the valid source pixels (GDAL >= 3.1)."""
    arr = arr[None] if arr.ndim == 2 else arr
    out = np.full((arr.shape[0], g["height"], g["width"]), np.nan, "float32")
    for i in range(arr.shape[0]):
        reproject(arr[i], out[i], src_transform=src_transform, src_crs=src_crs, src_nodata=np.nan,
                  dst_transform=Affine(*g["transform"]), dst_crs=CRS.from_user_input(g["crs"]),
                  dst_nodata=np.nan, resampling=Resampling[how])
    return out


def read_window(path, g, bands=None, margin=100, crs=None):
    """Read the part of a raster that covers the grid (+ margin m) as float with NaN nodata.
    Returns (array [b, r, c], transform, crs)."""
    l, b, r, t = bounds(g)
    with rasterio.open(path) as src:
        src_crs = src.crs or CRS.from_user_input(crs or g["crs"])
        if src_crs != CRS.from_user_input(g["crs"]):
            from rasterio.warp import transform_bounds
            l, b, r, t = transform_bounds(g["crs"], src_crs, l, b, r, t)
            margin = 0.002 if src_crs.is_geographic else margin
        win = from_bounds(l - margin, b - margin, r + margin, t + margin, src.transform)
        win = win.round_offsets().round_lengths().intersection(
            rasterio.windows.Window(0, 0, src.width, src.height))
        a = src.read(bands, window=win, masked=True)
        a = a.astype("float32").filled(np.nan)
        return a, src.window_transform(win), src_crs


def by_strips(g, fn, rows=128):
    """Run fn(sub_grid) -> [b, r, c] on row strips of the grid and stack them (saves memory)."""
    T, parts = Affine(*g["transform"]), []
    for r0 in range(0, g["height"], rows):
        h = min(rows, g["height"] - r0)
        sub = dict(g, height=h, transform=list(T * Affine.translation(0, r0))[:6])
        parts.append(fn(sub))
    return np.concatenate(parts, axis=1)


def assert_aligned(paths, g):
    """Every raster must have exactly the grid CRS, transform and shape."""
    T = Affine(*g["transform"])
    for p in paths:
        with rasterio.open(p) as src:
            ok = (src.width, src.height) == (g["width"], g["height"]) and src.transform.almost_equals(T)
            assert ok, f"not on the grid: {p}"
    print(f"{len(paths)} layers aligned with the grid")


def save_area(mask, g, path, layer):
    """Outline of the True pixels of a grid mask as one (multi)polygon, saved as a layer of a GeoPackage."""
    import geopandas as gpd
    from rasterio.features import shapes
    from shapely.geometry import shape
    from shapely.ops import unary_union
    geom = unary_union([shape(s) for s, v in shapes(mask.astype("uint8"), mask=mask, transform=Affine(*g["transform"])) if v])
    gpd.GeoDataFrame({"name": [layer], "area_km2": [geom.area / 1e6]}, geometry=[geom], crs=g["crs"]).to_file(path, layer=layer)


def footprint_corners(geom):
    """The 4 corners of the (tilted, square) PRISMA footprint: its pixel-step outline simplified to a quadrilateral.
    Returns (corners [[x, y]] counter-clockwise from the southernmost one, IoU of the quadrilateral with the outline)."""
    from shapely.geometry import Polygon
    from shapely.geometry.polygon import orient
    hull = geom.convex_hull
    quad = next((q for tol in range(30, 601, 30) if len((q := hull.simplify(tol)).exterior.coords) - 1 <= 4),
                hull.minimum_rotated_rectangle)
    pts = list(orient(quad).exterior.coords)[:-1]
    assert len(pts) == 4, f"footprint did not reduce to 4 corners: {len(pts)}"
    i = min(range(4), key=lambda k: pts[k][1])
    pts = pts[i:] + pts[:i]
    iou = Polygon(pts).intersection(geom).area / Polygon(pts).union(geom).area
    return [[round(x), round(y)] for x, y in pts], iou


def write_aoi_json(cfg, g):
    """aoi.json: the grid rectangle (GEE export extent) and the 4 corners of the AOI (prisma_footprint of aoi.gpkg)."""
    import geopandas as gpd
    from pyproj import Transformer
    out = cfg["paths"]["processed"]
    geom = gpd.read_file(out / "aoi.gpkg", layer="prisma_footprint").geometry.union_all()
    corners, iou = footprint_corners(geom)
    to_ll = Transformer.from_crs(g["crs"], "EPSG:4326", always_xy=True)
    l, b, r, t = bounds(g)
    d = {
        "crs": g["crs"],
        "grid_extent": {
            "description": "Bounding rectangle of the 30 m grid (PRISMA scene); extent of the GEE exports",
            "polygon": {"type": "Polygon", "coordinates": [[[l, b], [r, b], [r, t], [l, t], [l, b]]]},
            "crsTransform30": g["transform"],
        },
        "aoi_corners": {
            "description": f"AOI = PRISMA footprint minus a {cfg['aoi_trim_px']} px border (aoi.gpkg, layer prisma_footprint), "
                           "simplified to its 4 corners",
            "order": "S, E, N, W (counter-clockwise from the southernmost corner)",
            "area_km2": round(geom.area / 1e6, 1),
            "iou_with_footprint": round(iou, 4),
            "utm": corners,
            "lonlat_wgs84": [[round(v, 6) for v in to_ll.transform(x, y)] for x, y in corners],
        },
    }
    json.dump(d, open(out / "aoi.json", "w"), indent=1)
    return d


def load_aoi(cfg, g):
    """AOI mask on the grid = PRISMA scene without its 3 px border (aoi.gpkg from 01_grid.py)."""
    import geopandas as gpd
    from rasterio.features import rasterize
    d = gpd.read_file(cfg["paths"]["processed"] / "aoi.gpkg", layer="prisma_footprint")
    return rasterize(d.geometry, out_shape=(g["height"], g["width"]), transform=Affine(*g["transform"])) > 0
