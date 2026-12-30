"""Source-restricted data and calculations shared by the Streamlit portfolio.

Reads the approved public JavaScript data/catalog as JSON; no JavaScript
execution, external data, generated replacements, or private source files.
"""
from pathlib import Path
from functools import lru_cache
from base64 import b64encode
from html import escape
from math import sqrt, isfinite
import json
import mimetypes

ROOT = Path(__file__).resolve().parent
DOCS = ROOT / "docs"
CULTIVARS = ["C1", "C2", "C3", "C4"]
NITROGEN = [0, 75, 150, 225, 300]
YEARS = [2018, 2020, 2023, 2024, 2025]
MONTHS = ["April", "May", "June", "July", "August", "September"]
PERIODS = ["Growing_season", "All_months_pooled", "All_quarters_pooled", *MONTHS, "Q2", "Q3"]
METRICS = {
    "Expected_yield_t_ha": ("Expected yield", "t/ha"),
    "Grain_WP_kg_m3": ("Grain water productivity", "kg/m³"),
    "Biomass_WP_kg_m3": ("Biomass water productivity", "kg/m³"),
    "Planting_failure_pct": ("Planting failure", "%"),
    "Zero_yield_pct": ("Zero yield", "%"),
    "Below_1t_pct": ("Yield below 1 t/ha", "%"),
    "Below_2t_pct": ("Yield below 2 t/ha", "%"),
    "Below_3t_pct": ("Yield below 3 t/ha", "%"),
    "Yield_exceedance_50_t_ha": ("Yield at 50% exceedance", "t/ha"),
    "Yield_exceedance_70_t_ha": ("Yield at 70% exceedance", "t/ha"),
    "Yield_exceedance_90_t_ha": ("Yield at 90% exceedance", "t/ha"),
    "Yield_CV_pct": ("Yield coefficient of variation", "%"),
}
WATER_METRICS = {
    "Area_ha": ("Allocated area", "ha", 0),
    "ETa_Mm3": ("Allocated annual ET (T + E) volume", "million m³", 2),
    "AETI_Mm3": ("Allocated annual ET + interception volume", "million m³", 2),
    "T_Mm3": ("Allocated annual transpiration volume", "million m³", 2),
    "E_Mm3": ("Allocated annual evaporation volume", "million m³", 2),
    "I_Mm3": ("Allocated annual interception volume", "million m³", 2),
}
METHODS = {"Source_area": "Source-area allocation", "Capacity_capped": "Capacity-capped (sensitivity)"}
SYSTEMS = {"TA": "All systems (TA)", "TR": "Rainfed (TR)", "TI": "Irrigated (TI)"}
CROPS = {"maiz": "Maize", "coff": "Coffee", "bean": "Beans", "sugc": "Sugarcane", "sorg": "Sorghum"}
CATEGORIES = {"land": "Crop distribution & land cover", "water": "Water use & ET", "risk": "Climate & water-deficit risk", "yield": "Yield, reliability & productivity", "regression": "DSSAT–WaPOR comparison"}
WITHHELD = {"Growing_season_ET.png", "Growing_season_T.png", "All_months_pooled_ET.png"}
def read_bundle(path, prefix):
    text = path.read_text(encoding="utf-8").strip()
    if not text.startswith(prefix) or not text.endswith(";"):
        raise ValueError(f"Unexpected bundle format: {path.name}")
    return json.loads(text[len(prefix):-1].strip())

@lru_cache(maxsize=1)
def data():
    d = read_bundle(DOCS / "data.js", "window.AGRIGEO_DATA =")
    assert "landCover" not in d, "Use only the approved public data bundle"
    assert set(r["Crop"] for r in d["cropAccounting"]) == set(CROPS)
    assert all(set(r) == {"Method", "System", "Crop", *WATER_METRICS} for r in d["cropAccounting"])
    return d

@lru_cache(maxsize=1)
def figures():
    f = read_bundle(DOCS / "figures.js", "window.AGRIGEO_FIGURES =")
    assert len(f) == 70 and not (WITHHELD & {r["file"] for r in f}), "Use public portfolio version 2"
    return f

@lru_cache(maxsize=1)
def boundary():
    return read_bundle(DOCS / "boundary.js", "window.AGRIGEO_BOUNDARY =")

def boundary_rows():
    return [{"Ring": str(i), "Order": j, "Longitude": lon, "Latitude": lat}
            for i, ring in enumerate(boundary()["rings"]) for j, (lon, lat) in enumerate(ring)]

def annual_rows(metric, cultivar, nitrogen, start, end):
    j = 3 + data()["metrics"].index(metric)
    return [{"Year": r[0], "Value": r[j]} for r in data()["annual"] if r[1] == nitrogen and r[2] == cultivar and start <= r[0] <= end]

def grid_rows(metric, cultivar, nitrogen):
    j = 5 + data()["gridMetrics"].index(metric)
    return [{"Grid": r[0], "Longitude": r[1], "Latitude": r[2], "Value": r[j]} for r in data()["grid"] if r[3] == nitrogen and r[4] == cultivar]

def reg_rows(period, variable, cultivar, year=None):
    m = data()["matched"]
    if period in MONTHS:
        records = (r for r in m["month"] if r[2] == 4 + MONTHS.index(period))
    elif period == "All_months_pooled":
        records = m["month"]
    elif period == "All_quarters_pooled":
        records = m["quarter"]
    elif period in ("Q2", "Q3"):
        records = (r for r in m["quarter"] if r[2] == int(period[1]))
    elif period == "Growing_season":
        records = m["season"]
    else:
        raise ValueError("Unexpected period")
    j = 3 if variable == "ET" else 5
    return [{"Year": r[0], "Cultivar": r[1], "WaPOR": r[j], "DSSAT": r[j+1]}
            for r in records if r[1] == cultivar and (year is None or r[0] == year)
            and r[j] is not None and r[j+1] is not None and isfinite(r[j]) and isfinite(r[j+1])]

def regression_stats(rows):
    n = len(rows)
    s = {"n": n, "R2": None, "slope": None, "intercept": None, "RMSE_mm": None, "MAE_mm": None, "Bias_mm": None}
    if not n:
        return s
    x, y = [r["WaPOR"] for r in rows], [r["DSSAT"] for r in rows]
    errs = [b-a for a,b in zip(x,y)]
    s.update(RMSE_mm=sqrt(sum(v*v for v in errs)/n), MAE_mm=sum(abs(v) for v in errs)/n, Bias_mm=sum(errs)/n)
    mx,my = sum(x)/n,sum(y)/n
    xx,yy,xy = sum((v-mx)**2 for v in x), sum((v-my)**2 for v in y), sum((a-mx)*(b-my) for a,b in zip(x,y))
    if n >= 3 and xx > 0 and yy > 0:
        s.update(R2=min(1,max(0,xy*xy/(xx*yy))),slope=xy/xx,intercept=my-(xy/xx)*mx)
    return s

def selected_stats(period, variable, cultivar, year=None):
    if year is None:
        return next(s for s in data()["stats"] if s["period"] == period and s["variable"] == variable and s["cultivar"] == cultivar)
    return regression_stats(reg_rows(period, variable, cultivar, year))

def crop_rows(method, system):
    return [{**r, "Crop_name": CROPS[r["Crop"]]} for r in data()["cropAccounting"]
            if r["Method"] == method and r["System"] == system and r["Crop"] in CROPS]

def filter_figures(category=None, subtopic=None, kind=None, query=""):
    q=query.strip().casefold()
    return [f for f in figures() if (category is None or f["category"] == category)
            and (subtopic is None or f["subtopic"] == subtopic) and (kind is None or f["type"] == kind)
            and (not q or q in " ".join((f["title"],f["description"],f["period"],f["subtopic"],CATEGORIES[f["category"]])).casefold())]

def figure_path(f):
    path=(DOCS/"assets"/f["file"]).resolve()
    if path.parent != (DOCS/"assets").resolve() or f["file"] in WITHHELD:
        raise ValueError("Not an approved figure")
    return path

@lru_cache(maxsize=3)
def figure_data_uri(filename):
    f=next(f for f in figures() if f["file"] == filename)
    p=figure_path(f)
    return "data:"+(mimetypes.guess_type(p.name)[0] or "image/png")+";base64,"+b64encode(p.read_bytes()).decode("ascii")

def figure_html(f):
    """Position approved non-destructive labels exactly as on the Pages site."""
    uri=figure_data_uri(f["file"])
    parts=[f'<div style="position:relative;container-type:inline-size;width:100%;max-width:1250px;margin:auto;background:#fff;line-height:0;"><img src="{uri}" alt="{escape(f["title"],quote=True)}" style="display:block;width:100%;height:auto;">']
    for o in f["overlays"]:
        if o["label"] not in CULTIVARS:
            raise ValueError("Unexpected overlay")
        font="Georgia, Times New Roman, serif" if o.get("family")=="serif" else "Arial, sans-serif"
        justify="flex-start" if o.get("align")=="left" else "center"
        background="#fff"
        if o.get("stripe"):
            a,b=map(float,o["stripe"])
            background=f"linear-gradient(to right,#fff 0%,#fff {a}%,#222 {a}%,#222 {b}%,#fff {b}%,#fff 100%)"
        parts.append(f'<span style="position:absolute;left:{float(o["left"])}%;top:{float(o["top"])}%;width:{float(o["width"])}%;height:{float(o["height"])}%;display:flex;align-items:center;justify-content:{justify};font-family:{font};font-size:{float(o["font"])}cqw;line-height:1;white-space:nowrap;overflow:hidden;background:{background};color:#111;">{escape(o["label"])}</span>')
    for o in f.get("headingOverlays", []):
        parts.append(f'<span style="position:absolute;left:{float(o["left"])}%;top:{float(o["top"])}%;width:{float(o["width"])}%;height:{float(o["height"])}%;display:flex;align-items:center;justify-content:center;font-family:Arial,sans-serif;font-weight:600;font-size:{float(o["font"])}cqw;line-height:1;white-space:nowrap;overflow:hidden;background:#fff;color:#111;">{escape(o["label"])}</span>')
    parts.append("</div>")
    return "".join(parts)
