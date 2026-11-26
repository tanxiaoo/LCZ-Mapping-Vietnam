"""Extract metadata for the Hanoi / HCMC LCZ data inventory.

Reads only small files (GeoTIFF headers, GeoPackages); skips PRISMA .he5 cubes
to avoid hydrating ~2 GB OneDrive placeholders.

Usage: python scripts/inventory_extract.py <Research root> <out dir>
"""
import sys, os, glob, json
import rasterio
import geopandas as gpd

ROOT, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
CITIES = {"Hanoi": "PRISMA_S2_Processing_Hanoi", "HCMC": "PRISMA_S2_Processing_HCMC"}
SKIP = ("ipynb_checkpoints", ".virtual_documents", "Untitled Folder", "-DESKTOP-", "-LAPTOP-", "-Matej_Comp")


def rel(p):
    return os.path.relpath(p, ROOT).replace("\\", "/")


MAX_CLOUD_MB = 150  # don't hydrate cloud-only OneDrive files larger than this


def is_cloud_only(p):
    a = getattr(os.stat(p), "st_file_attributes", 0)
    return bool(a & 0x1000 or a & 0x400000)  # OFFLINE or RECALL_ON_DATA_ACCESS


def raster_info(p):
    mb = os.path.getsize(p) / 1e6
    if mb > MAX_CLOUD_MB and is_cloud_only(p):
        return dict(path=rel(p), size_mb=round(mb, 1), skipped="cloud-only, not downloaded")
    with rasterio.open(p) as r:
        d = dict(path=rel(p), size_mb=round(os.path.getsize(p) / 1e6, 1),
                 crs=str(r.crs), res=round(r.res[0], 2), width=r.width, height=r.height,
                 bands=r.count, dtype=r.dtypes[0], nodata=r.nodata,
                 bounds=[round(v) for v in r.bounds], descriptions=[x for x in r.descriptions if x])
        if r.width * r.height <= 25e6:  # stats only on small rasters
            a = r.read(1, masked=True)
            d.update(min=float(a.min()), max=float(a.max()), mean=round(float(a.mean()), 4))
    return d


def sample_info(p):
    g = gpd.read_file(p)
    cls = next((c for c in g.columns if c.lower() in ("lcz", "class", "lcz_class", "classid", "id_class", "code")), None)
    d = dict(path=rel(p), n_polygons=len(g), crs=str(g.crs), columns=[c for c in g.columns if c != "geometry"],
             class_field=cls, total_area_ha=round(g.to_crs(g.estimate_utm_crs()).area.sum() / 1e4, 1) if len(g) else 0)
    if cls:
        gu = g.to_crs(g.estimate_utm_crs())
        gu["a"] = gu.area / 1e4
        d["per_class"] = {str(k): dict(n=int(v["a"].count()), area_ha=round(v["a"].sum(), 1))
                          for k, v in gu.groupby(cls)}
    return d


res = {}
for city, folder in CITIES.items():
    base = os.path.join(ROOT, folder)
    tifs = [p for p in glob.glob(base + "/**/*.tif", recursive=True)
            if "imagery_S2_PRISMA" not in p and not any(s in p for s in SKIP)]
    paper = os.path.join(ROOT, "Project_Outputs", "data_paper_RemoteSensing", city)
    tifs += glob.glob(paper + "/**/*.tif", recursive=True)
    gpkgs = [p for p in glob.glob(base + "/layers/**/*.gpkg", recursive=True) + glob.glob(base + "/study_area/*.gpkg")
             + glob.glob(paper + "/**/*.gpkg", recursive=True) if not any(s in p for s in SKIP)]
    out = dict(rasters=[], samples=[])
    for p in sorted(tifs):
        try:
            out["rasters"].append(raster_info(p))
        except Exception as e:
            out["rasters"].append(dict(path=rel(p), error=str(e)))
    for p in sorted(gpkgs):
        try:
            out["samples"].append(sample_info(p))
        except Exception as e:
            out["samples"].append(dict(path=rel(p), error=str(e)))
    res[city] = out
    print(city, len(out["rasters"]), "rasters,", len(out["samples"]), "vectors")

# raw UCP inputs
raw = [p for p in glob.glob(os.path.join(ROOT, "LCZ_UCP_Data", "H*", "**", "*.tif"), recursive=True)
       if not any(s in p for s in SKIP)]
res["raw_ucp"] = []
for p in sorted(raw):
    try:
        res["raw_ucp"].append(raster_info(p))
    except Exception as e:
        res["raw_ucp"].append(dict(path=rel(p), error=str(e)))

json.dump(res, open(os.path.join(OUT, "inventory_raw.json"), "w"), indent=1, default=str)
print("written", os.path.join(OUT, "inventory_raw.json"))
