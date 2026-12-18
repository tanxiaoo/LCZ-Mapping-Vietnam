"""LCZ Vietnam pipeline. Import src before rasterio/geopandas so the bundled PROJ/GDAL data are used."""
import os

# Another PROJ/GDAL install (e.g. PostGIS) on PATH breaks the CRS lookups of the rasterio/pyproj wheels
for _k in ("PROJ_LIB", "PROJ_DATA", "GDAL_DATA"):
    if "postgresql" in os.environ.get(_k, "").lower():
        os.environ.pop(_k)
