"""Map layers from OpenStreetMap, each downloaded once and kept in data/raw/<city>/ (© OpenStreetMap contributors).
  city outline  the city relation as it was on the PRISMA date (so HCMC is the city before the July 2025 merger)
  basemap       OSM Standard tiles around the AOI. Tile policy: own User-Agent, local copy, credit on the map;
                a few low-zoom tiles only, never a bulk download. Run after 01_grid.py."""
import io
import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import src  # first: clears a conflicting PROJ/GDAL install from the environment
import geopandas as gpd
import numpy as np
import rasterio
import requests
from PIL import Image
from rasterio.transform import from_bounds
from shapely.geometry import LineString
from shapely.ops import polygonize, unary_union

from src.io import city_arg

UA = {"User-Agent": "lcz-static-map/1.0 (one-off figure basemap)"}
cfg = city_arg()


def get_boundary(out):
    """City relation on the PRISMA date, from the Overpass API."""
    out.parent.mkdir(parents=True, exist_ok=True)
    q = f'[out:json][timeout:180][date:"{cfg["dates"]["prisma"]}T00:00:00Z"];relation({cfg["osm_relation"]});out geom;'
    for attempt in range(8):                                          # the public server is often busy
        r = requests.post("https://overpass-api.de/api/interpreter", data={"data": q}, timeout=240,
                          headers=UA)
        if r.ok:
            break
        print("  server busy, retry", attempt + 1)
        time.sleep(20 * (attempt + 1))
    r.raise_for_status()
    rel = r.json()["elements"][0]
    ways = [LineString([(p["lon"], p["lat"]) for p in m["geometry"]])
            for m in rel["members"] if m["type"] == "way" and m["role"] in ("outer", "")]
    geom = unary_union(list(polygonize(unary_union(ways))))
    d = gpd.GeoDataFrame({"name": [rel["tags"].get("name:en")], "osm_relation": [rel["id"]], "date": [cfg["dates"]["prisma"]]},
                         geometry=[geom], crs=4326).to_crs(cfg["crs"])
    d.to_file(out, layer="boundary")
    print(f"{out.name}: {d.name[0]}, {d.area[0] / 1e6:.0f} km2, {len(d.get_coordinates())} points")


def get_basemap(out, zoom=11, pad=1500):
    """Mosaic of the OSM Standard tiles that cover the AOI, saved as a GeoTIFF in EPSG:3857."""
    aoi = gpd.read_file(cfg["paths"]["processed"] / "aoi.gpkg", layer="prisma_footprint")
    l, b, r, t = aoi.buffer(pad).to_crs(3857).total_bounds
    half, n = math.pi * 6378137, 2 ** zoom
    size = 2 * half / n                                           # tile width (m)
    xs = range(int((l + half) // size), int((r + half) // size) + 1)
    ys = range(int((half - t) // size), int((half - b) // size) + 1)
    img = np.zeros((3, 256 * len(ys), 256 * len(xs)), "uint8")
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            q = requests.get(f"https://tile.openstreetmap.org/{zoom}/{x}/{y}.png", headers=UA, timeout=60)
            if not q.ok or "blocked" in str(q.headers).lower():
                raise SystemExit(f"OSM refused the tile request ({q.status_code}); use another basemap provider")
            img[:, 256 * j:256 * (j + 1), 256 * i:256 * (i + 1)] = np.moveaxis(
                np.array(Image.open(io.BytesIO(q.content)).convert("RGB")), 2, 0)
            time.sleep(0.5)
    ext = (xs[0] * size - half, half - (ys[-1] + 1) * size, (xs[-1] + 1) * size - half, half - ys[0] * size)
    out.parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(out, "w", driver="GTiff", width=img.shape[2], height=img.shape[1], count=3, dtype="uint8",
                       crs="EPSG:3857", transform=from_bounds(*ext, img.shape[2], img.shape[1]), compress="deflate") as d:
        d.write(img)
    print(f"{out.name}: {len(xs) * len(ys)} tiles, zoom {zoom}")


for key, fn in (("boundary", get_boundary), ("basemap", get_basemap)):
    f = cfg["paths"][key]
    if f.exists():
        print(f"{f.name}: exists, kept")
    else:
        fn(f)
