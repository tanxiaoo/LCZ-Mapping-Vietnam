# Added reference polygons

New polygons for under-represented classes (doc/plan.md): Hanoi +8 LCZ 4; HCMC +12 (E +5 away from the
airport, 4 +2, 9 +2, B +2, G +1). Put one GeoPackage per city here (`hanoi/*.gpkg`, `hcmc/*.gpkg`, EPSG:32648,
field `LCZ` coded like the originals: 1-10, 101-107 = A-G).

Rules (WUDAPT; Stewart & Oke 2012; Demuzere et al. 2021): chosen without looking at any classification result,
labelled for 2025, far from each other and from existing polygons of the same class.

| City | File | Who | When | Basemap / imagery used | Notes |
|---|---|---|---|---|---|
| Hanoi | `hanoi/Hanoi_new_polygons_2025.gpkg` | Keerthana Kirubakaran | 2026-12-11 (file saved) | ESRI Satellite, images from 2025 | 8 polygons, LCZ 4; replace the first 5 of 2026-12-10 |
| HCMC | `hcmc/HCMC_new_polygons_2025.gpkg` | Keerthana Kirubakaran | 2026-12-11 | Google, 2025-03-30 | 12 polygons (E 5, 4 2, 9 2, B 2, G 1) |
