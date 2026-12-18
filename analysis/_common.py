"""Shared bits of the one-off analyses (analysis/a*.py): repo on the path, output folders, city names, GEE AOI."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import src  # noqa: E402,F401  first: clears a conflicting PROJ/GDAL install from the environment

NAMES = {"hanoi": "Hanoi", "hcmc": "Ho Chi Minh City"}
GEE_PROJECT = "ee-xiaoo-503606"


def out_dir(topic):
    """results/analysis/<topic>/, created if needed."""
    d = ROOT / "results" / "analysis" / topic
    d.mkdir(parents=True, exist_ok=True)
    return d


def ee_aoi(cfg, simplify=0, wgs84=False):
    """The project AOI (aoi.gpkg, layer prisma_footprint) as an ee.Geometry: in the grid CRS (planar), or in
    lon/lat (wgs84=True)."""
    import json
    import ee
    import geopandas as gpd
    d = gpd.read_file(cfg["paths"]["processed"] / "aoi.gpkg", layer="prisma_footprint")
    if wgs84:
        return ee.Geometry(json.loads(json.dumps(d.to_crs(4326).geometry.union_all().__geo_interface__)))
    geom = d.geometry.union_all()
    if simplify:
        geom = geom.simplify(simplify)
    return ee.Geometry(geom.__geo_interface__, cfg["crs"], False)


def ee_init(project=GEE_PROJECT):
    import ee
    ee.Initialize(project=project)
    return ee


def write_md(path, lines):
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
