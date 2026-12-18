"""Sentinel-1 GRD on Earth Engine: the collection used for the S1 layer, one image per acquisition,
duplicate products found and removed from the metadata (no dates are hard-coded).

Acquisition = one pass: platform + absolute orbit (the slices of that pass are mosaicked).
Duplicate   = a second product of the same platform, datatake and slice (the GEE archive sometimes holds two
              products of one slice, e.g. two processings with different product ids). Without this step the
              annual median would count such an acquisition twice."""
import pandas as pd

PROPS = ["system:index", "system:time_start", "platform_number", "orbitNumber_start", "relativeOrbitNumber_start",
         "missionDataTakeID", "sliceNumber"]


def collection(geom, cfg):
    """S1 GRD (linear power) of the year: IW, ascending, the configured relative orbit, VV + VH."""
    import ee
    y = cfg["dates"]["year"]
    return (ee.ImageCollection("COPERNICUS/S1_GRD_FLOAT").filterBounds(geom).filterDate(f"{y}-01-01", f"{y + 1}-01-01")
            .filter(ee.Filter.eq("instrumentMode", "IW"))
            .filter(ee.Filter.eq("orbitProperties_pass", "ASCENDING"))
            .filter(ee.Filter.eq("relativeOrbitNumber_start", cfg["s1_orbit"]))
            .filter(ee.Filter.listContains("transmitterReceiverPolarisation", "VV"))
            .filter(ee.Filter.listContains("transmitterReceiverPolarisation", "VH"))
            .select(["VV", "VH"]))


def products(col):
    """One row per product: id, date, platform, orbit, datatake, slice, acquisition key and duplicate flag
    (the first product of each platform + datatake + slice is kept, the others are duplicates)."""
    df = pd.DataFrame({p: col.aggregate_array(p).getInfo() for p in PROPS})
    df = df.rename(columns={"system:index": "id", "system:time_start": "t", "platform_number": "platform",
                            "orbitNumber_start": "abs_orbit", "relativeOrbitNumber_start": "rel_orbit",
                            "missionDataTakeID": "datatake", "sliceNumber": "slice"})
    df["date"] = pd.to_datetime(df.t, unit="ms").dt.normalize()
    df["acquisition"] = df.platform + "_" + df.abs_orbit.astype(str)
    df = df.sort_values(["acquisition", "slice", "id"]).reset_index(drop=True)
    df["duplicate"] = df.duplicated(["platform", "datatake", "slice"])
    return df


def per_acquisition(col, df):
    """ImageCollection with one image per acquisition: its non-duplicate products mosaicked (linear power)."""
    import ee
    keep = df[~df.duplicate]
    return ee.ImageCollection.fromImages(
        [col.filter(ee.Filter.inList("system:index", g.id.tolist())).mosaic()
         .set("system:time_start", int(g.t.min())) for _, g in keep.groupby("acquisition")])


def report(df):
    """Short log of products, acquisitions and duplicates."""
    d = df[df.duplicate]
    lines = [f"  S1: {len(df)} products -> {df.acquisition.nunique()} acquisitions; duplicate products removed: {len(d)}"]
    lines += [f"    duplicate {r.id} (datatake {r.datatake}, slice {r.slice}, {r.date:%Y-%m-%d})" for r in d.itertuples()]
    return "\n".join(lines)
