"""List Sentinel-2 L2A and Landsat C2 L2 scenes within +/-N days of each PRISMA acquisition (Earth Search STAC)."""
import json, sys, urllib.request
from datetime import date, timedelta
from pyproj import Transformer

# PRISMA footprints (UTM 48N, from classification notebooks) and dates
SITES = {
    "Hanoi": dict(bbox_utm=(567120, 2304240, 603660, 2340000), dates=["2025-01-27", "2025-11-13"]),
    "HCMC": dict(bbox_utm=(663120, 1175480, 699810, 1211000), dates=["2025-03-19"]),
}
WINDOW = int(sys.argv[1]) if len(sys.argv) > 1 else 30
tr = Transformer.from_crs(32648, 4326, always_xy=True)
URL = "https://earth-search.aws.element84.com/v1/search"
out = []
for city, s in SITES.items():
    x0, y0, x1, y1 = s["bbox_utm"]
    (lon0, lat0), (lon1, lat1) = tr.transform(x0, y0), tr.transform(x1, y1)
    for d in s["dates"]:
        d0 = date.fromisoformat(d)
        for coll in ["sentinel-2-l2a", "landsat-c2-l2"]:
            body = dict(collections=[coll], bbox=[lon0, lat0, lon1, lat1], limit=200,
                        datetime=f"{d0 - timedelta(WINDOW)}T00:00:00Z/{d0 + timedelta(WINDOW)}T23:59:59Z")
            req = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
            feats = json.load(urllib.request.urlopen(req, timeout=60))["features"]
            for f in feats:
                p = f["properties"]
                out.append(dict(city=city, prisma_date=d, collection=coll, id=f["id"], datetime=p["datetime"][:10],
                                delta_days=(date.fromisoformat(p["datetime"][:10]) - d0).days,
                                cloud=round(p.get("eo:cloud_cover", -1), 1),
                                tile=p.get("s2:mgrs_tile") or p.get("mgrs:utm_zone", "") and f"{p.get('mgrs:utm_zone')}{p.get('mgrs:latitude_band')}{p.get('mgrs:grid_square')}" or f"{p.get('landsat:wrs_path')}/{p.get('landsat:wrs_row')}",
                                platform=p.get("platform")))
json.dump(out, open("inventory/stac_near_prisma.json", "w"), indent=1)
for r in sorted(out, key=lambda r: (r["city"], r["prisma_date"], r["collection"], abs(r["delta_days"]))):
    if r["cloud"] <= 40:
        print(r["city"], r["prisma_date"], r["collection"][:8], r["datetime"], f'{r["delta_days"]:+d}d', r["tile"], r["platform"], f'cloud {r["cloud"]}%')
