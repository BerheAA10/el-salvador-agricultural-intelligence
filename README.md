# El Salvador AgriGeoInt

*Agricultural Geospatial Intelligence*

**Integrated Earth observation, geospatial analytics and process-based crop modeling for rainfed maize in El Salvador.**

[Explore the interactive dashboard locally](docs/index.html) · [Methodology and limitations](docs/methodology.html)

![Historical seasonal water deficit risk, El Salvador](docs/assets/45_water_deficit_risk.png)

*Historical seasonal water-deficit risk under 150 kg N/ha, 1995–2025. Mapped gap estimates are display support, not additional simulated observations.*

## Research problem

How can satellite observations, climate and soil inputs, spatial crop distributions, and a process-based crop model jointly characterize historical maize productivity and water-deficit risk?

This multidisciplinary research portfolio demonstrates geospatial data integration, model-output quality review, longitudinal and spatial analysis, regression diagnostics, reproducible visualization, and responsible scientific communication. It presents selected research outputs, not a complete end-to-end model reproduction or a validated advisory system.

## Study design and scope

| Component | Extent |
|---|---:|
| Historical modeling period | 1995–2025 |
| Native maize simulation grid locations | 247 |
| Cultivars | 4 |
| Nitrogen treatments | 5 |
| Designed scenario combinations | 153,140 |
| Annual national indicator rows | 620 |
| Long-term grid indicator rows | 4,940 |
| Matched DSSAT–WaPOR years | 2018, 2020, 2023, 2024, 2025 |
| Focal crops for annual landscape allocation | Maize, coffee, beans, sugarcane, sorghum |
| Selected original maps and figures | 70 |

The scenario count is the experimental design, not the number of successful planted runs.

## Workflow
```mermaid
flowchart LR
    C[CHIRPS v3 and NASA POWER] --> W[Weather preparation]
    H[HWSD v2] --> S[Soil preparation]
    P[MapSPAM 2020] --> G[Native maize grid]
    W --> D[DSSAT crop simulation]
    S --> D
    G --> D
    D --> Q[Historical indicator and risk analysis]
    A[AlphaEarth reference and Dynamic World] --> L[Spatial integration]
    F[WaPOR] --> L
    P --> L
    L --> R[Satellite and model comparison]
    D --> R
    Q --> V[Interactive portfolio]
    R --> V
```

## Interactive results

- Historical national yield, productivity, and production risk by cultivar, nitrogen rate, and year range.
- Native-grid spatial indicators with location selection, CSV exports and the supplied El Salvador national administrative boundary (WGS 84; display only).
- Descriptive satellite–crop-model agreement for ET and transpiration, by period, year and cultivar.
- Reported area and **area-allocated annual water volumes** for the five focal crops, with production-system and allocation-method filters.
- Searchable, filtered figure atlas, including 2025 landscape water-use maps and historical modeled yield and water-deficit risk. Three specific static ET/transpiration regression figures are reserved for manuscript preparation; the interactive comparison remains available.

## Scientific safeguards

The portfolio distinguishes crop-model results, satellite-derived landscape observations, and area-based crop-water allocation scenarios. None is presented as independent field validation. The national Dynamic World composition figure, internal threshold diagnostic maps, and unvalidated cross-crop ET-depth, ET-ratio and water-productivity rankings are excluded from this public-facing selection. The National Forest Inventory estimate and satellite land-cover definitions should not be treated as equivalent.

The original crop simulation and GIS workflows, full source tables, private inputs, and excluded diagnostic figures are intentionally maintained separately. The dashboard contains only selected derived records and visual outputs. The Pythia implementation is referenced in the source project, but its separate implementation and validation are not established here.

## Technology

Python-based geospatial and model-output workflows; DSSAT; raster and tabular data processing; ordinary least-squares regression; vanilla JavaScript, HTML/CSS and Canvas for the interactive portfolio. Dashboard code requires no server, API key, external JavaScript package or login.

## Run locally

Open `docs/index.html` in a modern browser. To serve the same static files over HTTP:

```bash
python -m http.server 8000 -d docs
```

Open http://localhost:8000. Dashboard checks (Node.js required):

```bash
node tests/check_dashboard.cjs
```

These checks cover selected filter results, navigation, data restrictions, overlay metadata, and figure references. They are not field validation or end-to-end crop-model reproduction.

## Sources and use

- [DSSAT](https://dssat.net/)
- [CHIRPS rainfall](https://www.chc.ucsb.edu/data/chirps)
- [NASA POWER](https://power.larc.nasa.gov/)
- [MapSPAM](https://www.mapspam.info/)
- [FAO WaPOR](https://www.fao.org/in-action/remote-sensing-for-water-productivity/wapor-data/en)
- [Dynamic World](https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_DYNAMICWORLD_V1)
- [MARN forest inventory](https://visorsima.ambiente.gob.sv/detalle-ecosistema/1)

See the methodology for interpretation and limitations. Public visibility is not an open-source or data license. No blanket redistribution license is asserted for the research figures, derived data, or third-party source products; their respective rights and terms apply.
