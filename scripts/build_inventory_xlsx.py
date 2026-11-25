"""Build the Hanoi / HCMC LCZ data inventory workbook.

Inputs: inventory/inventory_raw.json, inventory/samples_per_class.json, inventory/stac_near_prisma.json
(produced by inventory_extract.py, the sample check, and stac_near_prisma.py) plus facts collected
from the notebooks / research notes (hard-coded below, with the source named in each row).
"""
import json, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

HERE = os.path.dirname(os.path.abspath(__file__))
INV = os.path.join(HERE, "..", "inventory")
OUT = os.path.join(INV, "LCZ_Vietnam_Data_Inventory.xlsx")
ROOT = r"C:\Users\user\OneDrive - Politecnico di Milano\Giovanna Venuti's files - Research"

raw = json.load(open(os.path.join(INV, "inventory_raw.json")))
per_class = json.load(open(os.path.join(INV, "samples_per_class.json")))
stac = json.load(open(os.path.join(INV, "stac_near_prisma.json")))

FONT = "Arial"
HDR_FILL = PatternFill("solid", fgColor="1F3864")
TODO_FILL = PatternFill("solid", fgColor="FFF2CC")   # to be confirmed / filled
ISSUE_FILL = PatternFill("solid", fgColor="FCE4D6")  # known problem
OK_FILL = PatternFill("solid", fgColor="E2EFDA")
thin = Side(style="thin", color="BFBFBF")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
TBC = "TO CONFIRM"

wb = Workbook()


def sheet(title, headers, rows, widths, note=None, table=True):
    ws = wb.create_sheet(title)
    r0 = 1
    if note:
        ws.cell(1, 1, note).font = Font(name=FONT, italic=True, size=9, color="595959")
        ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(headers))
        ws.row_dimensions[1].height = 30
        ws.cell(1, 1).alignment = Alignment(wrap_text=True, vertical="top")
        r0 = 2
    for j, h in enumerate(headers, 1):
        c = ws.cell(r0, j, h)
        c.font = Font(name=FONT, bold=True, color="FFFFFF", size=10)
        c.fill = HDR_FILL
        c.alignment = Alignment(wrap_text=True, vertical="center")
        c.border = BORDER
    for i, row in enumerate(rows, r0 + 1):
        for j, v in enumerate(row, 1):
            c = ws.cell(i, j, v)
            c.font = Font(name=FONT, size=9)
            c.alignment = Alignment(wrap_text=True, vertical="top")
            c.border = BORDER
            if isinstance(v, str):
                if v.startswith(TBC) or v.startswith("?"):
                    c.fill = TODO_FILL
                elif v.startswith("ISSUE") or v.startswith("MISSING"):
                    c.fill = ISSUE_FILL
    for j, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(j)].width = w
    ws.freeze_panes = ws.cell(r0 + 1, 2)
    if table and rows:
        ref = f"A{r0}:{get_column_letter(len(headers))}{r0 + len(rows)}"
        t = Table(displayName=title.replace(" ", "_").replace("-", "_"), ref=ref)
        t.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showRowStripes=False)
        ws.add_table(t)
    return ws


def r(path):
    return "Research\\" + path.replace("/", "\\")


def rinfo(city, needle):
    for x in raw[city]["rasters"] + raw["raw_ucp"]:
        if needle in x["path"]:
            return x
    return {}


def rng(city, needle, unit=""):
    x = rinfo(city, needle)
    if "min" in x:
        return f"{x['min']:.2f}–{x['max']:.2f}{unit} ({x['dtype']}, {x['crs']})"
    return "not read (cloud-only file)" if x else "file not found"


LCZ = {1: "1 Compact high-rise", 2: "2 Compact mid-rise", 3: "3 Compact low-rise", 4: "4 Open high-rise",
       5: "5 Open mid-rise", 6: "6 Open low-rise", 7: "7 Lightweight low-rise", 8: "8 Large low-rise",
       9: "9 Sparsely built", 10: "10 Heavy industry", 101: "A Dense trees", 102: "B Scattered trees",
       103: "C Bush, scrub", 104: "D Low plants", 105: "E Bare rock or paved", 106: "F Bare soil or sand",
       107: "G Water"}

# ------------------------------------------------------------------ README
ws = wb.active
ws.title = "README"
readme = [
    ("LCZ classification – Hanoi & Ho Chi Minh City: data and code inventory", True),
    ("Prepared for: Prof. M. A. Brovelli (task: complete data inventory before redesigning experiments for the Remote Sensing revision).", False),
    ("Prepared by: Keerthana Kirubakaran (with Xiao). Status: DRAFT – compiled 25 Nov 2026 from the shared OneDrive 'Research' folder; items in yellow need confirmation from Matej.", False),
    ("", False),
    ("Root folder of all paths:  " + ROOT + "   (shown as 'Research\\...' below)", False),
    ("", False),
    ("Sheets", True),
    ("1_Imagery – every PRISMA / Sentinel-2 / Landsat scene available for the two cities, with date, level, resolution, cloud cover and use.", False),
    ("2_S2_Landsat_near_PRISMA – Sentinel-2 L2A and Landsat C2-L2 scenes within ±30 days of each PRISMA date (public STAC catalogue, not yet downloaded).", False),
    ("3_Samples – training / testing polygon sets: final sets used for the paper maps, master collections and revision history.", False),
    ("4_Samples_per_class – polygons, area and test-to-train distance per LCZ class for the final sets.", False),
    ("5_UCPs – the five Urban Canopy Parameters: source, reference date, resolution, processing, value ranges and storage.", False),
    ("6_Code – notebooks / scripts, what they do, key settings, and whether they were run for Vietnam.", False),
    ("7_Products – LCZ maps, intermediate products and accuracy tables (with provenance of the paper maps).", False),
    ("8_Accuracy_versions – OA values reported in different documents (they do not all agree).", False),
    ("9_Gaps_and_issues – missing data / information and inconsistencies to resolve before new experiments.", False),
    ("", False),
    ("Colour legend", True),
    ("Yellow cell = to be confirmed or filled in (mostly by Matej).", "todo"),
    ("Orange cell = known problem, inconsistency or missing item.", "issue"),
    ("", False),
    ("How the information was obtained", True),
    ("• File metadata (resolution, CRS, bands, value ranges, polygon counts/areas) read directly from the GeoTIFF / GeoPackage files with rasterio/geopandas – scripts in projects\\LCZ\\scripts (inventory_extract.py).", False),
    ("• Sentinel-2 cloud cover / processing baseline from each SAFE's MTD_MSIL2A.xml (tile-level values).", False),
    ("• PRISMA metadata from file names and notebook outputs; the 2 GB .he5 files were NOT opened (cloud-only on OneDrive), so PRISMA cloud cover is still to be extracted.", False),
    ("• Methods/settings from notebook code and outputs, Research_Notes (LCZ.docx, table_OA.docx, List_of_PCs.docx, Summary_Steps_LCZ_Mapping_for_reference.docx, Draft_Part_of_Research_Publication.docx), Documents\\UCP Methodology.docx, Project_Outputs\\LCZ_Status_Report.pdf and the GEE scripts.", False),
    ("• Paper-map provenance established by byte-identical (MD5) match between Project_Outputs\\data_paper_RemoteSensing maps and the classified_images runs.", False),
    ("• Methodology reference: Vavassori et al. (2024), JAG 131, 103944, https://doi.org/10.1016/j.jag.2024.103944. The Vietnam manuscript and reviewer comments have not been received yet.", False),
]
for i, (t, style) in enumerate(readme, 1):
    c = ws.cell(i, 1, t)
    c.alignment = Alignment(wrap_text=True, vertical="top")
    if style is True:
        c.font = Font(name=FONT, bold=True, size=12 if i == 1 else 10)
    else:
        c.font = Font(name=FONT, size=10)
        if style == "todo":
            c.fill = TODO_FILL
        if style == "issue":
            c.fill = ISSUE_FILL
ws.column_dimensions["A"].width = 150

# ------------------------------------------------------------------ 1 Imagery
H = ["City", "Sensor", "Product / processing level", "Acquisition date", "Time (UTC)", "Scene / tile ID",
     "Native resolution", "Bands used in workflow", "Cloud cover (%)", "No-data in tile (%)", "Proc. baseline",
     "Used for LCZ map?", "Paired / co-registered with", "Storage location", "Derived products", "Known limitations / notes"]
s2 = {  # from MTD_MSIL2A.xml
    ("Hanoi", "20240427"): ("T48QWJ 0.08 / T48QXJ 2.39", "0.0 / 28.5", "05.10"),
    ("Hanoi", "20250112"): ("T48QWJ 0.12 / T48QXJ 0.00", "0.0 / 26.6", "05.11"),
    ("Hanoi", "20251113"): ("T48QWJ 1.33 / T48QXJ 2.20", "0.0 / 27.5", "05.11"),
    ("HCMC", "20240416"): ("T48PXS 0.89 / T48PXT 1.07", "49.5 / 69.0", "05.10"),
}
S2BANDS = "9 bands at 20 m: B2, B3, B4, B5, B6, B7, B8A, B11, B12 (10 m bands resampled)"
PRBANDS = "VNIR 66 + SWIR 173 = 239 bands (incl. zero/overlap bands) → PCA → 10 PCs; PAN 5 m for pan-sharpening tests"
img = [
    ["Hanoi", "PRISMA", "L2D (geocoded BOA reflectance), STD", "2025-01-27", "03:42", "PRS_L2D_STD_20250127034205_20250127034209_0001.he5",
     "30 m VNIR/SWIR; 5 m PAN", PRBANDS, TBC + " (in HDF5 attributes; file not downloaded)", "–", "–",
     "NO – co-registered only", "S2 2024-04-27 (9 months earlier) used as co-registration reference",
     r("PRISMA_S2_Processing_Hanoi/imagery_S2_PRISMA") + " (2.08 GB)",
     "PRISMA_outputs/coregistered/PR_20250127_30m.tif, PR_VNIR_…, PR_pan_…, PR_rgbn_…; no PCs / classification found",
     "ISSUE: processed to co-registration only. The 'training/testing_set_20250127' files are copies of the S2 April-2024 run_8 samples, not samples made for this image."],
    ["Hanoi", "PRISMA", "L2D, STD", "2025-11-13", "03:42", "PRS_L2D_STD_20251113034218_20251113034222_0001.he5",
     "30 m VNIR/SWIR; 5 m PAN", PRBANDS + "; 8 PCs kept after manual removal", TBC + " (in HDF5 attributes)", "–", "–",
     "YES – paper PRISMA map (30 m)", "S2 2025-11-13 (same day)", r("PRISMA_S2_Processing_Hanoi/imagery_S2_PRISMA") + " (2.08 GB)",
     "coregistered cubes, PCs/PCs_20251113_30m.tif (10 PCs), PCs/N_PCs/N_PCs_20251113_30m.tif (8 PCs), classified maps",
     "Best case: same-day PRISMA–S2 pair → like-for-like comparison possible. GeFolki shift before correction ≈ 2–3 px (u 2.2, v −2.9 px)."],
    ["Hanoi", "Sentinel-2A", "L2A (BOA)", "2024-04-27", "03:25", "S2A_MSIL2A_20240427T032521_N0510_R018_T48QWJ + T48QXJ",
     "10/20/60 m", S2BANDS, s2[("Hanoi", "20240427")][0], s2[("Hanoi", "20240427")][1], s2[("Hanoi", "20240427")][2],
     "Early runs only (run_1–8, not in paper)", "Reference for PRISMA 2025-01-27 co-registration",
     r("PRISMA_S2_Processing_Hanoi/imagery_S2_PRISMA"), "S2_outputs/January/S2_20240427_20m(_all_bands)_clip.tif, 30 m and 5 m versions",
     "Stored in sub-folder 'January' although acquired in April (folder named after PRISMA month)."],
    ["Hanoi", "Sentinel-2A", "L2A (BOA)", "2025-01-12", "03:31", "S2A_MSIL2A_20250112T033111_N0511_R018_T48QWJ + T48QXJ",
     "10/20/60 m", S2BANDS, s2[("Hanoi", "20250112")][0], s2[("Hanoi", "20250112")][1], s2[("Hanoi", "20250112")][2],
     "One run (run_1, not in paper)", "Closest stored S2 to PRISMA 2025-01-27 (−15 d) but NOT used as co-registration reference",
     r("PRISMA_S2_Processing_Hanoi/imagery_S2_PRISMA"), "S2_outputs/January/S2_20250112_*.tif; classified_Random Forest_20250112_*_run_1.tif", ""],
    ["Hanoi", "Sentinel-2B", "L2A (BOA)", "2025-11-13", "03:29", "S2B_MSIL2A_20251113T032909_N0511_R018_T48QWJ + T48QXJ",
     "10/20/60 m", S2BANDS, s2[("Hanoi", "20251113")][0], s2[("Hanoi", "20251113")][1], s2[("Hanoi", "20251113")][2],
     "YES – paper S2 map (20 m)", "PRISMA 2025-11-13 (same day)", r("PRISMA_S2_Processing_Hanoi/imagery_S2_PRISMA"),
     "S2_outputs/November/S2_20251113_*.tif, classified maps", ""],
    ["HCMC", "PRISMA", "L2D, STD", "2025-03-19", "03:25", "PRS_L2D_STD_20250319032507_20250319032511_0001.he5",
     "30 m VNIR/SWIR; 5 m PAN", PRBANDS + "; 5 PCs in N_PCs file (see Gaps #11)", TBC + " (in HDF5 attributes)", "–", "–",
     "YES – paper PRISMA map (30 m)", "S2 2024-04-16 (11 months earlier) used as co-registration reference",
     r("PRISMA_S2_Processing_HCMC/imagery_S2_PRISMA") + " (2.08 GB)",
     "coregistered cubes, PCs_20250319_30m.tif (10 PCs), N_PCs_20250319_30m.tif (5 PCs), classified maps",
     "Only cloud-free PRISMA scene for HCMC (persistent cloud). GeFolki shift ≈ 1–3 px. Research note LCZ.docx wrongly dates it '25 March 2019'."],
    ["HCMC", "Sentinel-2B", "L2A (BOA)", "2024-04-16", "03:05", "S2B_MSIL2A_20240416T030529_N0510_R075_T48PXS + T48PXT",
     "10/20/60 m", S2BANDS, s2[("HCMC", "20240416")][0], s2[("HCMC", "20240416")][1], s2[("HCMC", "20240416")][2],
     "YES – paper S2 map (20 m)", "PRISMA 2025-03-19 (−337 d)", r("PRISMA_S2_Processing_HCMC/imagery_S2_PRISMA"),
     "S2_outputs/March/S2_20240416_*.tif, classified maps",
     "ISSUE: 11 months before PRISMA and classified with a different polygon set → PRISMA vs S2 comparison in HCMC is not like-for-like. Closer S2 scenes exist (sheet 2)."],
    ["Hanoi", "Landsat 8/9", "GEE exports (RGB composites and LST from ST_B10) – C2 L2 assumed",
     "17 dates 2016-06-01 … 2025-03-22", "–", "see folder", "30 m (TIR 100 m resampled)", "RGB, LST only", TBC, "–", "–",
     "NO – used for the LST study", "–", r("Vietnam/LST/RGB Landsat Images/RGB_Hanoi") + " ; " + r("Vietnam/LST/LST_Rasters_from_LST_Band/Hanoi"),
     "LST rasters (two methods)", "No Landsat surface-reflectance stack exists for the LCZ workflow. Landsat scenes near the PRISMA dates exist (sheet 2)."],
    ["HCMC", "Landsat 8/9", "GEE exports (RGB composites and LST) – C2 L2 assumed",
     "23 dates 2015-01-24 … 2025-02-28", "–", "see folder", "30 m (TIR 100 m resampled)", "RGB, LST only", TBC, "–", "–",
     "NO – used for the LST study", "–", r("Vietnam/LST/RGB Landsat Images/RGB_HCMC") + " ; " + r("Vietnam/LST/LST_Rasters_from_LST_Band"),
     "LST rasters", "As above. Scene list / cloud screening documented in Vietnam\\LST\\Satellite Image availbaility\\LST_Image_Check.docx."],
]
sheet("1_Imagery", H, img, [8, 11, 20, 12, 7, 34, 13, 30, 20, 12, 8, 20, 28, 40, 40, 50],
      note="One row per acquisition (Sentinel-2: both tiles of the same date in one row). Cloud cover for S2 = tile-level CLOUDY_PIXEL assessment from MTD_MSIL2A.xml (not over the city only).")

# ------------------------------------------------------------------ 2 near-PRISMA candidates
rows = []
for x in sorted(stac, key=lambda r: (r["city"], r["prisma_date"], r["collection"], abs(r["delta_days"]), r["datetime"])):
    if x["cloud"] > 40:
        continue
    have = (x["collection"] == "sentinel-2-l2a" and x["datetime"].replace("-", "") in ("20240427", "20250112", "20251113", "20240416"))
    rows.append([x["city"], x["prisma_date"], "Sentinel-2 L2A" if x["collection"].startswith("sentinel") else "Landsat C2 L2",
                 x["platform"], x["datetime"], x["delta_days"], abs(x["delta_days"]), x["tile"], x["cloud"],
                 "YES (in folder)" if have else "no – downloadable", x["id"]])
sheet("2_S2_Landsat_near_PRISMA",
      ["City", "PRISMA date", "Collection", "Platform", "Acquisition date", "Δ days vs PRISMA", "|Δ| days",
       "MGRS tile / WRS path-row", "Scene cloud cover (%)", "Already stored?", "STAC item ID"],
      rows, [8, 12, 15, 12, 13, 10, 8, 16, 12, 18, 46],
      note="Earth Search STAC (element84) query on the PRISMA footprint, ±30 days, scene cloud ≤ 40 %. Cloud % is for the whole tile/scene – a city-level cloud check is still needed. "
           "Best candidates: HCMC – S2 2025-02-28 (−19 d, 2–7 %), S2 2025-03-12 (−7 d, 12–24 %), S2 2025-03-27 (+8 d), L8 2025-03-17 (−2 d, 9.5 %). Hanoi Jan – S2 2025-01-17 (−10 d, ~0 %), L8 2025-01-17 (0.2 %).")

# ------------------------------------------------------------------ 3 Samples
def cls_list(p):
    for s in raw["Hanoi"]["samples"] + raw["HCMC"]["samples"]:
        if s["path"].endswith(p) and "per_class" in s:
            return ", ".join(LCZ.get(int(float(k)), k).split(" ", 1)[0] for k in s["per_class"])
    return ""


def samp(city, p):
    for s in raw[city]["samples"]:
        if s["path"].endswith(p):
            return s
    return {}


ref_img = (TBC + ". Per JAG paper & notes: PRISMA RGB (30 m) for land cover, PRISMA PAN (5 m) for boundaries, building-height layer for built-up "
           "classes; Google Earth / VHR basemaps likely – confirm with Matej. Guidelines: Research\\PRISMA_S2_Processing_HCMC\\layers\\LCZ_Samples\\Guidelines_Mapping_LCZs_09102024.pdf")
split = "Polygon-level random 70/30 split (QGIS 'Random extract within subsets' + 'Difference'); single split; not spatially blocked"
srows = []
for city, d, role, f, use, prov in [
    ("Hanoi", "2025-11-13", "Training", "layers/training_samples/training_set_20251113.gpkg", "Paper maps (PRISMA + S2)", "= Hanoi_polygons_of_each_run/training_set_20251113_run_4_GBA.gpkg"),
    ("Hanoi", "2025-11-13", "Testing", "layers/testing_samples/testing_set_20251113.gpkg", "Paper maps (PRISMA + S2)", "= testing_set_20251113_run_4_GBA.gpkg"),
    ("HCMC", "2025-03-19", "Training", "layers/training_samples/training_set_20250319.gpkg", "Paper PRISMA map", "= LCZ_Samples/training_set_20250319_PRISMA.gpkg"),
    ("HCMC", "2025-03-19", "Testing", "layers/testing_samples/testing_set_20250319.gpkg", "Paper PRISMA map", "= LCZ_Samples/testing_set_20250319_PRISMA.gpkg"),
    ("HCMC", "2024-04-16", "Training", "layers/training_samples/training_set_20240416.gpkg", "Paper S2 map", "= LCZ_Samples/training_set_20240416_Sentinel.gpkg; 68 % area overlap with the PRISMA set"),
    ("HCMC", "2024-04-16", "Testing", "layers/testing_samples/testing_set_20240416.gpkg", "Paper S2 map", "= LCZ_Samples/testing_set_20240416_Sentinel.gpkg"),
]:
    s = samp(city, f.split("/")[-1])
    srows.append([city, d, role, "FINAL (paper)", s.get("n_polygons"), s.get("total_area_ha"), cls_list(f.split("/")[-1]),
                  use, prov, split, ref_img, s.get("crs"),
                  r(f"PRISMA_S2_Processing_{city}/{f}") + " ; copy in Project_Outputs\\data_paper_RemoteSensing\\" + city + "\\training_samples"])
for city, f, role, note in [
    ("Hanoi", "layers/Sample_Collection/samples/LCZ_Samples_Hanoi.gpkg", "Master collection", "Likely the full pool before splitting – " + TBC),
    ("Hanoi", "layers/Sample_Collection/samples_april_2024.gpkg", "Master collection (Apr 2024)", "Pool for S2 2024-04-27 runs"),
    ("Hanoi", "layers/training_samples/training_set_20250127.gpkg", "Training (labelled 2025-01-27)", "ISSUE: identical to training_set_20240427_run_8 (April-2024 S2 samples)"),
    ("Hanoi", "layers/testing_samples/testing_set_20250127.gpkg", "Testing (labelled 2025-01-27)", "ISSUE: identical to testing_set_20240427_run_8"),
    ("HCMC", "layers/LCZ_Samples/Main_Samples_20240416.gpkg", "Master collection (S2 date)", "Pool split into the 20240416 sets"),
    ("HCMC", "layers/LCZ_Samples/Main_Samples_20250319.gpkg", "Master collection (PRISMA date)", "Pool split into the 20250319 sets"),
    ("HCMC", "layers/LCZ_Samples/Training_Samples_hcmc_reference_old/training_set_20250319.gpkg", "Superseded set", "Older 239-polygon set (status report runs)"),
]:
    s = samp(city, f.split("/")[-1])
    srows.append([city, "–", role, "Other", s.get("n_polygons"), s.get("total_area_ha"), cls_list(f.split("/")[-1]),
                  "–", note, "–", "–", s.get("crs"), r(f"PRISMA_S2_Processing_{city}/{f}")])
srows.append(["Hanoi", "2024-04-27 → 2025-11-13", "Revision history", "History", None, None, "",
              "–", "15 train/test pairs in Sample_Collection\\Hanoi_polygons_of_each_run: run_1–8 (S2 2024-04-27), run_1 (2025-01-27), run_1–3 and run_4–6_GBA (2025-11-13). "
              "Samples were revised iteratively while checking test accuracy (see LCZ.docx).", split, "–", "EPSG:32648",
              r("PRISMA_S2_Processing_Hanoi/layers/Sample_Collection/Hanoi_polygons_of_each_run")])
srows.append(["HCMC", "2024–2025", "Revision history", "History", None, None, "", "–",
              "No per-run folder for HCMC; revisions described in LCZ_Status_Report.pdf (fewer/smaller large low-rise polygons, more compact low-rise & sparsely built).",
              split, "–", "EPSG:32648", r("PRISMA_S2_Processing_HCMC/layers/LCZ_Samples")])
sheet("3_Samples", ["City", "Image date", "Role", "Status", "N polygons", "Area (ha)", "LCZ classes present", "Used for",
                    "Provenance / identical copies", "Split method", "Reference imagery used to digitise", "CRS", "Storage location"],
      srows, [8, 13, 18, 11, 9, 9, 30, 18, 45, 32, 45, 11, 60])

# ------------------------------------------------------------------ 4 per class
prow = []
for key, rowsd in per_class.items():
    city, d = key.split("_")
    for c, v in rowsd.items():
        prow.append([city, f"{d[:4]}-{d[4:6]}-{d[6:]}", LCZ.get(int(c), c), v["n_train"], v["n_test"],
                     v["ha_train"], v["ha_test"], v["med_dist_test_to_train_m"], v["pct_test_within_250m"]])
ws4 = sheet("4_Samples_per_class", ["City", "Image date", "LCZ class", "Train polygons", "Test polygons", "Train area (ha)",
                                     "Test area (ha)", "Median distance test→nearest train polygon of same class (m)",
                                     "% test polygons < 250 m from same-class train polygon"],
            prow, [8, 12, 22, 10, 10, 11, 11, 22, 20],
            note="Final paper sample sets. Test pixels per class (='support' in the accuracy tables) = test area / pixel area. Very few test polygons per class (1–7) → class accuracies rest on 1–7 spatial units.")
n = len(prow) + 2
ws4.cell(n + 2, 1, "Totals per sample set").font = Font(name=FONT, bold=True, size=9)
for k, key in enumerate(per_class):
    city, d = key.split("_")
    row = n + 3 + k
    ws4.cell(row, 1, city).font = Font(name=FONT, bold=True, size=9)
    ws4.cell(row, 2, f"{d[:4]}-{d[4:6]}-{d[6:]}").font = Font(name=FONT, bold=True, size=9)
    for col in "DEFG":
        c = ws4[f"{col}{row}"]
        c.value = f'=SUMIFS({col}$3:{col}${n},$A$3:$A${n},$A{row},$B$3:$B${n},$B{row})'
        c.font = Font(name=FONT, bold=True, size=9)
        c.number_format = "#,##0.0" if col in "FG" else "#,##0"

# ------------------------------------------------------------------ 5 UCPs
U = []
for city in ["Hanoi", "HCMC"]:
    P = f"PRISMA_S2_Processing_{city}/layers"
    rawdir = f"LCZ_UCP_Data/{city}/Raw_UCPs"
    U += [
        [city, "Building Height (BH)", "Global Building Atlas (GBA), Zhu et al. 2025 – building heights rasterised at 3 m",
         TBC + " (GBA release 2025; source imagery epoch to check)", "3 m (rasterised)",
         "Mean aggregation to 20/30 m (r.resamp.stats); min-max scaled to [0,1] (normalisation.ipynb)",
         "20 m, 30 m (also 3 m)", "AV 20 m: " + rng(city, f"{P}/UCPs_AV/20m/Building_Heights"),
         r(rawdir + "/Building_Height_GBA"), r(P + "/UCPs_AV ; " + P + "/UCPs_S"), r(f"Project_Outputs/data_paper_RemoteSensing/{city}/UCPs_AV_20m"),
         "GBA chosen after Milan comparison (RMSE 7.0 m, IoU 0.77); not validated in Vietnam. Earlier runs used Google Open Buildings 2.5D (4 m, 2023) – see last rows."],
        [city, "Building Surface Fraction (BSF)", "Derived from GBA BH (BH>0 → 1)", "as BH", "3 m",
         "Binary → mean aggregation to 20/30 m = fraction", "20 m, 30 m", "AV 20 m: " + rng(city, f"{P}/UCPs_AV/20m/Building_Surface"),
         r(rawdir + "/Building_Height_GBA"), r(P + "/UCPs_AV ; " + P + "/UCPs_S"), r(f"Project_Outputs/data_paper_RemoteSensing/{city}/UCPs_AV_20m"),
         "Inherits GBA footprint errors (omission of small/informal buildings)."],
        [city, "Impervious Surface Fraction (ISF)", "ESA WorldCover v200 (2021), built-up class → binary", "2021", "10 m",
         "Binary built-up → aggregation to 20/30 m → fraction", "20 m, 30 m", "AV 20 m: " + rng(city, f"{P}/UCPs_AV/20m/Imperviousness"),
         r(rawdir + ("/ESA_Land_Cover_2021" if city == "Hanoi" else "/ESA_Land_cover_2021")),
         r(P + "/UCPs_AV ; " + P + "/UCPs_S"), r(f"Project_Outputs/data_paper_RemoteSensing/{city}/UCPs_AV_20m"),
         "ISSUE: proxy – 'built-up' ≠ imperviousness (roads/paved yards partly missed). Documentation conflicts: 'UCP Methodology.docx' describes ESRI 10 m LULC (2023) + 3×3 focal mean; ESRI rasters also stored → " + TBC + " which source the paper maps used."],
        [city, "Tree Canopy Height (TCH)", "ETH Global Sentinel-2 Canopy Height (Lang et al.)", "2020", "10 m",
         "Mean aggregation to 20/30 m; scaled [0,1]", "20 m, 30 m" + (" (10 m AV also)" if city == "HCMC" else ""),
         "AV 20 m: " + rng(city, f"{P}/UCPs_AV/20m/Tree_Canopy"),
         r(rawdir + ("/Canopy_Height_Hanoi" if city == "Hanoi" else "/Canopy Height")), r(P + "/UCPs_AV ; " + P + "/UCPs_S"),
         r(f"Project_Outputs/data_paper_RemoteSensing/{city}/UCPs_AV_20m"), "5-year gap to imagery; ETH model saturates/underestimates in urban areas."],
        [city, "Sky View Factor (SVF)", "SAGA SVF on (a) ALOS AW3D30 v3.2 DSM and (b) GBA BH 3 m; final = pixel-wise minimum of (a) and (b)",
         "ALOS DSM 2006–2011; GBA as BH", "30 m DSM; 3 m BH", "SAGA Sky View Factor, radius 100 m, 16 sectors; each resampled to 20/30 m, then min()",
         "20 m, 30 m", "AV 20 m: " + rng(city, f"{P}/UCPs_AV/20m/Sky_View"),
         r(rawdir + ("/ALOS_DSM_Hanoi" if city == "Hanoi" else "/ALOS DSM")) + " + GBA", r(P + "/UCPs_AV ; " + P + "/UCPs_S"),
         r(f"Project_Outputs/data_paper_RemoteSensing/{city}/UCPs_AV_20m"),
         "Ad-hoc combination; ALOS 30 m DSM is old and coarse for SVF. SVF and ISF were re-made in Jan 2026 ('after fixing SVF and IMD' in table_OA.docx)."],
    ]
for city, d in [("Hanoi", "Hanoi_Processed_UCP_based_on_google_Heights"), ("HCMC", "HCMC_Processed_UCP_based_on_google_heights")]:
    U.append([city, "ALT. version: all 5 UCPs from Google Open Buildings 2.5D Temporal (4 m, 2023)",
              "GOOGLE/Research/open-buildings-temporal/v1 (GEE)", "2023", "4 m", "As above",
              "20 m, 30 m", "BH AV 20 m: " + rng(city, f"{d}/UCPs_AV/20m/Building_Heights"),
              r(f"LCZ_UCP_Data/{city}/Raw_UCPs/Building_Height_Google"), r(f"LCZ_UCP_Data/{d}"), "–",
              "Used for the first runs (status report: HCMC OA 79 %; Hanoi run_2 91.4 %). Useful for a UCP-source sensitivity test."])
U.append(["Both", "Other global building data stored", "UT-GLOBUS, Microsoft footprints, Google Open Buildings v3 polygons (15 GB CSV), GBA vector", "–", "vector",
          "Downloaded for the global-product comparison", "–", "–", r("Vietnam/Available_Global_Datasets_Vietnam"), "–", "–",
          "Index note says this folder can be deleted (re-downloadable)."])
sheet("5_UCPs", ["City", "UCP", "Source dataset", "Reference date", "Native resolution", "Processing", "Output resolution(s)",
                 "Value range (actual values, from file)", "Raw data location", "Processed (AV = actual values, S = scaled 0–1)",
                 "Copy used for paper", "Known limitations / notes"],
      U, [8, 22, 34, 18, 12, 34, 13, 34, 38, 44, 40, 55],
      note="GEE download scripts: Research\\GEE Codes (ALOS_DSM, ESA_land_cover, ESRI_Land_cover, ETH_Tree_Canopy_Height, GISD impervious, Google_Open_Building_4m, UT-Globus, Microsoft). "
           "Classification uses the scaled UCPs_S layers clipped to the study area (layers\\UCPs_S\\clipped for PRISMA 30 m, clipped_S2 for S2 20 m).")

# ------------------------------------------------------------------ 6 Code
code = [
    ["1 - S2_Preprocessing.ipynb", "Merge the 2 S2 tiles, convert JP2→GeoTIFF, stack 9 bands, clip, resample to 20/30/5 m", "functions.py",
     "EPSG:32648; tiles 48QWJ/QXJ (Hanoi), 48PXS/PXT (HCMC)", "Yes (both cities)", "S2_outputs/<Month>/S2_<date>_*.tif"],
    ["2 - PRISMA_S2_coregistration.ipynb", "Read PRISMA L2D HDF5, build VNIR/SWIR/PAN cubes, co-register to S2 with GeFolki (optical flow)", "functions.py, GeFolki",
     "Red band (665 nm); S2 resampled to 30 m bilinear; 2 iterations; residual shift < 0.05 px", "Yes (both)", "PRISMA_outputs/coregistered/PR_<date>_30m.tif (+VNIR, PAN 5 m, RGBN)"],
    ["3 / 3a / 3b / 3c - Plotting_*.ipynb", "Spectral signatures, Jeffries–Matusita separability (PRISMA, S2, pan-sharpened), UCP distributions per LCZ", "functions_separability.py",
     "JM on training samples; PRISMA sampled every 10 bands", "Partly – only spectral-signature PNGs in figures/; HCMC spectral_separability/ PNGs labelled 'August' (Rome?) " + TBC, "figures/*.png"],
    ["4 - PCA.ipynb", "PCA of the PRISMA cube (scikit-learn), export first 10 PCs; noisy PCs removed manually in QGIS → N_PCs", "functions.py",
     "10 PCs; manual visual removal (no criterion recorded)", "Yes", "PCs/PCs_<date>_30m.tif (10), PCs/N_PCs/N_PCs_<date>_30m.tif (Hanoi 8, HCMC 5)"],
    ["4b - MNF.ipynb (Hanoi only)", "Minimum Noise Fraction test as alternative to PCA (removes all-zero bands first)", "–", "–", "Exploratory, Hanoi only", "–"],
    ["5 - Classification.ipynb (PRISMA)", "Rasterise training polygons, stack N_PCs + 5 UCPs, RF with GridSearchCV, predict, 3×3 median filter",
     "functions.py", "Features: Hanoi 13 (8 PCs+5 UCPs), HCMC 15 in saved run; 80/20 pixel split of TRAINING pixels; GridSearchCV 5-fold, 24 combos (criterion, max_features, n_estimators), scoring=accuracy; best Hanoi = entropy/auto/500; random_state NOT fixed",
     "Yes", "classified_images/classified_RandomForest_<date>[_medianfilter]_30m_<run>.tif"],
    ["5a - Classification_S2.ipynb", "Same for S2 (9 bands + 5 UCPs = 14 features) at 20 m", "functions_s2only.py",
     "random_state=0; best Hanoi = entropy/log2/500; permutation importance (n_repeats=10)", "Yes", "classified_images/S2/…_20m_<run>.tif"],
    ["5b - Classification_pan.ipynb", "Classification on pan-sharpened PRISMA (5 m)", "functions_s2pan.py", "Paths still point to Milan-era 'layers/ucp' files", "NO evidence of Vietnam outputs", "–"],
    ["5c - Classification_withouth_UCP.ipynb", "PRISMA PCs only (no UCPs)", "functions.py", "Paths still Milan-era", "ISSUE: Hanoi notebook is empty (0 MB); HCMC has code; no without-UCP maps saved", "–"],
    ["5d - Classification_S2_without_UCP.ipynb", "S2 bands only (no UCPs)", "functions_s2only.py", "Paths still Milan-era", "ISSUE: no without-UCP maps saved", "–"],
    ["6 - Validation.ipynb (PRISMA)", "Accuracy on independent TEST polygons (rasterised 30 m): OA, precision, recall, F1; LCZ Generator inter-comparison (stratified 1,500 px)",
     "functions.py", "Hanoi: 8,340 test px → OA 0.901 (revision_run_1)", "Accuracy: yes. LCZ-Generator part: code from Milan, no Vietnam outputs", "Overall_accuracy_PRISMA_*.xlsx (in Project_Outputs)"],
    ["6a - Validation_S2.ipynb", "Same for S2 (20 m test raster) + PRISMA/S2/LCZ-Gen inter-comparison", "functions_s2only.py",
     "Hanoi: 18,809 test px → OA 0.884", "Accuracy: yes. Inter-comparison cells contain hard-coded Milan matrices", "Overall_accuracy_S2_*.xlsx"],
    ["6b - Validation_LCZGen.ipynb", "Accuracy of LCZ Generator map on test samples", "functions.py", "Last executed on Rome 2024-09-10 (OA 0.353)",
     "MISSING for Vietnam", "–"],
    ["functions*.py", "Shared helpers (paths, clipping, rasterising, PCA, RF tuning, accuracy, stratified sampling)", "–",
     "Hard-coded S2 tile names / EPSG per city; each city folder has its own copy", "–", "–"],
    ["layers/UCPs_AV/normalisation.ipynb", "Min–max scaling of UCPs_AV → UCPs_S", "–", "–", "Yes", "layers/UCPs_S"],
    ["GEE Codes/*.txt", "Download of UCP source datasets and LST", "–", "see sheet 5", "Yes", "LCZ_UCP_Data"],
    ["Notebooks_GitHub_Repo/", "Cleaned copy of notebooks 1–6a for GitHub (Jan 2026)", "–", "Differs from the city copies (e.g. no 3b-pan, 5b–5d, 6b)", "–", "Upstream: github.com/gisgeolab/LCZ-ODC"],
    ["LCZ_env.yml", "Conda environment (Python 3.10, rasterio 1.3, scikit-learn 1.2.2, GDAL 3.6, TF/XGBoost)", "–", "Exported from the original author's Windows machine; exact pins", "–", "–"],
]
sheet("6_Code", ["Notebook / script", "Purpose", "Helper module", "Key settings (from code / outputs)", "Run for Vietnam? / status", "Main outputs"],
      code, [36, 50, 20, 60, 40, 50],
      note="Each city folder (Research\\PRISMA_S2_Processing_Hanoi, _HCMC) holds its own copy of notebooks 1–6b and functions*.py. Notebooks must run in order 1→6; paths are relative to the city folder.")

# ------------------------------------------------------------------ 7 Products
prod = [
    ["Hanoi", "LCZ map – PRISMA 30 m (paper)", "Project_Outputs/data_paper_RemoteSensing/Hanoi/LCZ_maps/classified_RandomForest_20251113_medianfilter_30m_Hanoi_PRISMA.tif",
     "= classified_images/classified_RandomForest_20251113_medianfilter_30m_revision_run_1.tif", "OA 90.1 % (8,340 test px)", "Samples run_4_GBA; UCP version " + TBC + " (GBA after SVF/IMD fix?)"],
    ["Hanoi", "LCZ map – S2 20 m (paper)", "…/Hanoi/LCZ_maps/classified_Random Forest_20251113_medianfilter_20m_Hanoi_S2.tif",
     "= classified_images/S2/classified_Random Forest_20251113_medianfilter_20m_revision_run_1.tif", "OA 88.4 % (18,809 test px)", "Same samples as PRISMA"],
    ["HCMC", "LCZ map – PRISMA 30 m (paper)", "…/HCMC/LCZ_maps/classified_RandomForest_20250319_medianfilter_30m_PRISMA_HCMC.tif",
     "= classified_images/classified_RandomForest_20250319_medianfilter_30m_revision_run_2.tif", "OA 77.3 % (13,030 test px)", "UCP version " + TBC],
    ["HCMC", "LCZ map – S2 20 m (paper)", "…/HCMC/LCZ_maps/classified_Random Forest_20240416_medianfilter_20m_S2_HCMC.tif",
     "= classified_images/S2/classified_Random Forest_20240416_medianfilter_20m_run_2.tif", "OA 65.4 %", "ISSUE: run_2 (Google-UCP era?) while PRISMA is revision_run_2 – " + TBC + " that both used the same UCP version"],
    ["Both", "Accuracy tables (paper)", "Project_Outputs/data_paper_RemoteSensing/<city>/tables_overall_accuracies/*.xlsx", "–", "Per-class precision/recall/F1/support + OA", "No confusion matrices saved, no kappa/CI"],
    ["Both", "Other classification runs", "PRISMA_S2_Processing_<city>/classified_images (+/S2)", "Hanoi: 8 PRISMA + 18 S2 maps (filtered); HCMC: 5 PRISMA + 4 S2", "Run tags: run_n, revision_run_n, GBA_run_1", "Inputs per run not logged"],
    ["Both", "PRISMA principal components", "PCs/PCs_<date>_30m.tif (10 PCs), PCs/N_PCs/N_PCs_<date>_30m.tif", "Hanoi 2025-11-13 only; HCMC 2025-03-19", "–", "No PCs for Hanoi 2025-01-27"],
    ["Both", "Co-registered PRISMA cubes", "PRISMA_outputs/coregistered/PR_<date>_30m.tif (1.4 GB), PR_VNIR_, PR_pan_ (5 m), PR_rgbn_", "All 3 PRISMA scenes", "–", "Not-co-registered versions also kept (…_NotCor_)"],
    ["Both", "S2 stacks", "S2_outputs/<Month>/S2_<date>_{20m,30m,5m}[_all_bands]_clip.tif", "All S2 scenes", "–", "Folder months named after PRISMA, not S2 date"],
    ["Both", "Rasterised samples", "layers/{training,testing}_samples/*_{20m,30m}.tif", "–", "–", "ISSUE: Hanoi testing_set_20251113_30m.tif tagged EPSG:32633 (values/grid are UTM 48N)"],
    ["Both", "Figures", "figures/spectral_signatures_*.png; HCMC spectral_separability/*.png", "–", "–", "JM matrices for Vietnam " + TBC],
    ["Both", "Study areas", "study_area/study_area_<date>.gpkg (PRISMA bbox ≈ 1,300 km²), study_area_Jan_2026.gpkg (≈ 3,100 km²); Vietnam/Study Area Boundaries/{hanoi,hcmc}.gpkg", "–", "–", "Purpose of the larger Jan-2026 extent " + TBC],
    ["HCMC/Rome", "Earlier deliverables", "Project_Outputs/LCZ_Maps, PRISMA_RGB, Training_samples (June 2025 meeting)", "HCMC 20250319 older map", "OA 79 % (status report)", "Superseded"],
]
sheet("7_Products", ["City", "Product", "Location (relative to Research\\)", "Provenance / content", "Accuracy", "Notes"],
      prod, [9, 30, 70, 60, 26, 55])

# ------------------------------------------------------------------ 8 Accuracy versions
acc = [
    ["Hanoi", "PRISMA", "2025-11-13", 90.1, "Paper table (Overall_accuracy_PRISMA_13112025.xlsx); table_OA.docx 'after fixing SVF and IMD'", "revision_run_1"],
    ["Hanoi", "PRISMA", "2025-11-13", 89.4, "LCZ.docx / table_OA.docx first results (GBA UCPs, SVF/IMD issues)", "GBA_run_1"],
    ["Hanoi", "PRISMA", "2025-11-13", 92.7, "LCZ.docx – after refining class 105 (Google UCPs)", "run_3/4?"],
    ["Hanoi", "PRISMA", "2025-11-13", 91.4, "LCZ.docx run_2 (Google UCPs)", "run_2"],
    ["Hanoi", "S2", "2025-11-13", 88.4, "Paper table; table_OA.docx after fix", "revision_run_1"],
    ["Hanoi", "S2", "2025-11-13", 89.5, "LCZ.docx (GBA UCPs)", "GBA_run_1"],
    ["Hanoi", "S2", "2025-11-13", 92.6, "LCZ.docx – after refining class 105", "?"],
    ["Hanoi", "S2", "2024-04-27", 86.3, "table_OA.docx after fix (86.5 first)", "?"],
    ["HCMC", "PRISMA", "2025-03-19", 77.3, "Paper table; table_OA.docx after fix", "revision_run_2"],
    ["HCMC", "PRISMA", "2025-03-19", 79.2, "LCZ.docx / table_OA.docx first results (GBA)", "GBA_run_1"],
    ["HCMC", "PRISMA", "2025-03-19", 79.5, "LCZ.docx (Google UCPs) – date mis-typed '25/03/2019'", "?"],
    ["HCMC", "PRISMA", "2025-03-19", 79.0, "LCZ_Status_Report.pdf (Google UCPs, 4th run)", "run_5?"],
    ["HCMC", "S2", "2024-04-16", 65.4, "Paper table; table_OA.docx after fix", "run_2"],
    ["HCMC", "S2", "2024-04-16", 68.0, "LCZ.docx (Google and GBA UCPs)", "run_2 / GBA_run_1"],
]
sheet("8_Accuracy_versions", ["City", "Sensor", "Image date", "OA (%)", "Source document", "Map run (if known)"],
      acc, [9, 9, 12, 8, 80, 22],
      note="All OAs are pixel-based on the independent test polygons of the same date. Values differ because samples and UCP versions changed between runs; the paper should use one documented version per map.")

# ------------------------------------------------------------------ 9 Gaps
G = [
    ["Background", "Manuscript and reviewer comments", "Not yet received.", "All", "Share manuscript + reviews", "Prof. Brovelli", "High"],
    ["Imagery", "PRISMA scene metadata (cloud %, viewing/sun angles, processing version)", "Stored in the .he5 attributes; files are cloud-only and were not opened.", "Methodology",
     "Extract HDF5 attributes for the 3 scenes (script ready) or Matej to provide", "Keerthana / Matej", "Medium"],
    ["Imagery", "HCMC: no Sentinel-2 close to the PRISMA date", "Paper S2 map is 2024-04-16 (−337 d) with a different polygon set (68 % overlap) → PRISMA-vs-S2 difference mixes sensor, date and sample effects. "
     "Candidates: S2 2025-02-28 (−19 d, 2–7 %), 2025-03-12 (−7 d, 12–24 %), 2025-03-27 (+8 d, 6–34 %).", "PRISMA vs S2",
     "Check city-level cloud on candidates; download best S2 L2A; reuse PRISMA polygons", "Keerthana / Xiao", "High"],
    ["Imagery", "Hanoi PRISMA 2025-01-27 unused", "Only co-registered (to S2 2024-04-27). Its 'samples' are copies of April-2024 S2 samples. S2 2025-01-17 (−10 d, ~0 %) and L8 2025-01-17 available.",
     "PRISMA vs S2 / temporal robustness", "Decide whether to add as 2nd date (needs own samples, PCs, S2 pair)", "Team", "Medium"],
    ["Imagery", "Co-registration reference dates", "PRISMA co-registered to S2 acquired 9–11 months apart (HCMC, Hanoi Jan).", "Methodology", "Re-run co-registration to the near-date S2 once downloaded", "Keerthana", "Medium"],
    ["Imagery", "Landsat", "No Landsat reflectance in the LCZ workflow (only LST/RGB exports). Prof. asked for Landsat availability → candidates in sheet 2.", "PRISMA vs multispectral",
     "Decide if Landsat is needed (e.g. WUDAPT/LCZ Generator baseline)", "Team", "Low"],
    ["Samples", "Reference imagery & protocol for the polygons", "Not documented which basemaps/VHR imagery and dates were used to digitise; local expert check (Pham Thy) only for HCMC map.", "Validation",
     "Matej to document; consider independent local validation", "Matej", "High"],
    ["Samples", "Master pool vs final sets", "Several pools (Hanoi 261/186 polygons; HCMC 198/195/239). Samples were revised over many runs while monitoring test accuracy → risk of optimistic test OA.", "Validation",
     "Freeze one master pool per city; define split before any tuning", "Matej / team", "High"],
    ["Validation", "Small, single-split test set", "Hanoi 79 / HCMC 60 test polygons; 1–7 per class (Hanoi Open high-rise: 1). Single random 70/30 split, no confidence intervals, no repeated or spatially blocked CV, pixel-based OA.", "Validation",
     "Plan repeated / spatial-block CV, polygon-level metrics, CIs, area-weighted accuracy", "Team", "High"],
    ["Validation", "Hyper-parameter tuning", "GridSearchCV on random pixel splits of training polygons (CV ≈ 0.96, inflated by autocorrelation); PRISMA notebook has no fixed random_state.", "Methodology",
     "Group-by-polygon CV; fix seeds; log parameters per run", "Team", "Medium"],
    ["PRISMA", "Number / choice of PCs", "Hanoi N_PCs file = 8 PCs but List_of_PCs.docx says 3 of 10 removed (=7); HCMC N_PCs = 5 PCs but the saved run used 15 features (10 PCs + 5 UCPs?). Removal by visual check, no criterion; PCA run on full cube incl. zero/noisy bands; bad-band removal test (Tasks Feb 2026) status unknown.",
     "PRISMA contribution", "Matej to confirm PCs used per paper map; document bad-band list", "Matej", "High"],
    ["Experiments", "No 'without UCP' / 'UCP only' results for Vietnam", "Notebooks 5c/5d not run (Hanoi 5c empty); no feature-importance outputs saved.", "Role of UCPs vs spectra",
     "Needed for the ablation design (spectral only / UCP only / both, PRISMA vs S2)", "Team", "High"],
    ["Experiments", "No benchmark comparison for Vietnam", "LCZ Generator / global LCZ map (Demuzere et al. 2022) comparison not done (6b last run on Rome).", "Validation", "Obtain LCZ Generator run or global LCZ map for both cities", "Team", "Medium"],
    ["Experiments", "Spectral separability for Vietnam", "Only spectral-signature PNGs; JM matrices not found for Hanoi; HCMC PNGs labelled 'August' (possibly Rome).", "PRISMA contribution", TBC + " with Matej; re-run 3a if missing", "Matej", "Medium"],
    ["UCPs", "Which UCP version per paper map", "Google-based, GBA first-run and GBA 'after SVF/IMD fix' versions exist; filenames don't record it; HCMC S2 paper map is 'run_2' (older).", "Role of UCPs",
     "Matej to confirm; record UCP version in run logs", "Matej", "High"],
    ["UCPs", "Source and date consistency", "ISF: ESA WorldCover 2021 vs ESRI 2023 (documents disagree); UCP dates 2006–2023 vs imagery 2024–25; GBA validated only in Milan (RMSE 7 m); no Vietnamese local building/height data.", "Role of UCPs",
     "Confirm ISF source; look for local reference data (cadastre, OSM heights) for a Vietnam check", "Team", "Medium"],
    ["Data quality", "CRS / leftover files", "Hanoi testing_set_20251113_30m.tif tagged EPSG:32633 (grid is UTM 48N); HCMC clipped_S2 UCPs for 20240812/20240910 are Rome leftovers (EPSG:32633); duplicate '-DESKTOP-…' files.", "Reproducibility",
     "Clean folders before re-running", "Keerthana", "Low"],
    ["Documentation", "Conflicting OA values", "Different OAs for the same map in different notes (sheet 8); HCMC PRISMA date mis-typed as 2019 in LCZ.docx.", "All", "Single results log per run", "Team", "Medium"],
    ["Documentation", "Class sets differ", "Hanoi 10 classes, HCMC 14; rationale for Hanoi exclusions in LCZ.docx (rare compact high/mid-rise, no dense trees / sparsely built).", "Methodology", "State class sets and rationale in paper", "Team", "Low"],
    ["Reproducibility", "Environment and code versions", "City folders hold diverged copies of the notebooks; LCZ_env.yml is a Windows-specific full export.", "Reproducibility",
     "Single version-controlled repo + minimal environment", "Keerthana", "Low"],
]
sheet("9_Gaps_and_issues", ["Category", "Item", "Evidence / details", "Reviewer theme affected", "Action needed", "Who", "Priority"],
      G, [14, 34, 80, 22, 44, 16, 9])
ws9 = wb["9_Gaps_and_issues"]
for row in ws9.iter_rows(min_row=2, min_col=7, max_col=7):
    for c in row:
        if c.value == "High":
            c.fill = ISSUE_FILL
        elif c.value == "Medium":
            c.fill = TODO_FILL
        elif c.value == "Low":
            c.fill = OK_FILL

wb.save(OUT)
print("saved", OUT)
