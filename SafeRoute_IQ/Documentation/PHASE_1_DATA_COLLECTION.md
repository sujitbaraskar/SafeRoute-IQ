# SafeRoute IQ — Phase 1: Requirement Analysis & Data Collection

**Project:** SafeRoute IQ – Prediction of Indian Traffic Accident Blackspots Using Geospatial Data Analytics (2024–2025)
**Scope:** All India (all states/UTs where data is available) + separate Maharashtra analysis + 2024 vs 2025 comparison
**Status:** Phase 1 plan. No coding or fabricated data. Awaiting confirmation before Phase 2.

---

## 1. The honest data picture (read this first)

There are two different kinds of data in this project, and they must never be mixed:

1. **Aggregated official statistics (real, downloadable):** MoRTH / data.gov.in publish state/UT-wise and category-wise totals — accidents, persons killed, persons injured — broken down by road category, month, time, weather, junction type, vehicle type, violation, etc. This is genuine data for EDA, SQL, trend analysis and the Power BI dashboard.
2. **Per-accident geo-tagged records (real, but NOT publicly downloadable for all India):** Exact latitude/longitude, date/time, weather and severity for every individual accident live in the government's **e-DAR** central repository, which serves implementing/state agencies. There is no open all-India CSV with one row per accident and exact coordinates for 2024–2025.

**Consequence for the design:** EDA, state/Maharashtra analysis, 2024 vs 2025 comparison, SQL and dashboard pages 1 & 3 run on real official data. DBSCAN hotspot detection, Folium accident heatmaps and Random Forest risk classification need per-accident coordinates; until such data is obtained (institutional request to a state transport/police department, or an official blackspot list with coordinates), those modules are built and verified on **clearly labelled synthetic demonstration data** and on **official blackspot lists** (real locations, state-wise counts; some state/NHAI lists carry chainage/coordinates). Synthetic results will never be presented as real findings.

### Verified headline figures (official)

| Year | Accidents | Persons killed | Persons injured | Source |
|---|---|---|---|---|
| 2024 | 4,87,707 | 1,77,175 | 4,71,441 | MoRTH, Road Accidents in India 2024 |
| 2025 | 5,03,945 | 1,84,769 | 4,94,321 | MoRTH, Road Accidents in India 2025 (released Dec 2026) |

2025 vs 2024: accidents +3.3%, deaths +4.3%, injuries +4.9%. Tamil Nadu recorded the most accidents in both years (67,526 in 2024; 71,221 in 2025); Uttar Pradesh recorded the most deaths (24,118 in 2024; 27,205 in 2025); Maharashtra was third in deaths (15,715 in 2024; 16,030 in 2025) with 36,118 accidents in 2024 and 36,766 in 2025.

**Revision warning:** Provisional e-DAR figures given to Parliament in July 2026 (2025: 5,13,563 accidents, 1,83,382 fatalities) differ from the published Road Accidents in India 2025 report (5,03,945 / 1,84,769). This project uses the published annual-report figures as primary and records the provisional series separately, never merging them silently.

**Blackspots:** 13,795 blackspots identified on National Highways (state-wise list, Lok Sabha Q.2867, 12-12-2024; Maharashtra: 642). A newer exercise using e-DAR data for 2023–2025 identified 6,358 black-spot corridors (Maharashtra: 477) — a different method and period, so it is tracked as a separate layer, not a replacement count.

## 2. Dataset download links

### 2.1 Official aggregated statistics (primary, real)

- **data.gov.in — Road Accidents in India catalogs (MoRTH):** search "Road Accidents in India 2024" on https://www.data.gov.in — state/UT-wise resources for accidents, killed, injured, by road category, violation, weather, junction, month and time. Example resources:
  - State/UT-wise accidents on National Highways 2021–2024: https://www.data.gov.in/resource/stateut-wise-number-road-accidents-national-highways-2021-2024
  - State/UT-wise accidents on State Highways 2021–2024: https://www.data.gov.in/resource/stateut-wise-number-road-accidents-state-highways-2021-2024
  - Note: data.gov.in downloads/API generally need a free account login.
- **MoRTH annual reports (PDF):** "Road Accidents in India 2024" and "Road Accidents in India 2025", Transport Research Wing — https://morth.nic.in (Road Safety / publications section). These contain the full state, city, month, time, weather, road-category and severity tables.
- **Parliament annexures (official state-wise tables, PDF):**
  - State-wise accidents & fatalities 2022–2025 (Lok Sabha Q.914, 23-07-2026; 2025 = provisional e-DAR): https://sansad.in/getFile/lsapps/loksabhaquestions/annex/188/AU914_XKgSoy.pdf
  - State-wise accidents, fatalities & injuries 2021–2025 (Lok Sabha Q.1939, 30-07-2026): https://sansad.in/getFile/lsapps/loksabhaquestions/annex/188/AU1939_spQtse.pdf
  - State-wise accidents & fatalities 2020–2024 (Rajya Sabha Q.1227, 10-12-2025): https://sansad.in/getFile/annex/269/AU1227_uqqpf0.pdf?source=pqars

### 2.2 Official blackspot data (real locations layer)

- State-wise NH blackspots, 13,795 total (Lok Sabha Q.2867, 12-12-2024): https://eparlib.sansad.in/bitstream/123456789/3000972/1/AU2867_OroLJ8.pdf
- Black-spot corridors 2023–2025 from e-DAR, 6,358 total, state-wise (Rajya Sabha Q.2013, 05-08-2026): https://sansad.in/getFile/annex/271/AU2013_05p2MI.pdf?source=pqars
- State/NHAI blackspot lists with location name, NH number, chainage and often latitude/longitude (e.g., Kerala Road Safety Authority list; NHAI regional rectification lists) — collected state by state in Phase 1; Maharashtra list is a priority.

### 2.3 Reference / derived geographical data

- **OpenStreetMap** (https://www.openstreetmap.org) — road network, state/district boundaries (via GeoPandas/OSMnx or boundary shapefiles) for map overlays. This is reference geography, not accident data.
- **State/UT centroid coordinates** — derived reference points used only to place state-level markers on maps; labelled as derived, never as accident locations.

### 2.4 Per-accident data (needed for ML/geospatial modules)

- **e-DAR** — geo-tagged per-accident records; agency access only, no public download.
- **Institutional request** — geocoded police accident records for Maharashtra or a selected city (the route most published Indian blackspot studies use).
- **Kaggle "Road Accidents in India"** — MoRTH-sourced but older (2001–2014) and aggregated; useful for ML practice only, not for 2024–2025 findings.
- **Synthetic demonstration data** — generated by the project, clearly labelled, only to build/test DBSCAN, Folium and Random Forest code until real geocoded data arrives.

## 3. Availability and limitations

| Requirement | Available? | Limitation |
|---|---|---|
| 2024 state/UT accidents, deaths, injured | Yes, official | Aggregated, not per-accident |
| 2025 state/UT accidents, deaths, injured | Yes, official report (Dec 2026) | data.gov.in 2025 catalog may lag; use report tables |
| Monthly / time / weather / road-type breakdowns | Yes, in MoRTH reports & data.gov.in | Mostly national or state level, not district |
| District-wise accidents | Partial | MoRTH does not publish district-wise figures; state sources needed |
| Exact accident latitude/longitude | No (public) | e-DAR restricted; official blackspot lists are the real-location substitute |
| Official blackspot definition | Yes | ~500 m stretch, 5 fatal/grievous accidents or 10 fatalities in previous 3 calendar years (MoRTH/NHAI protocol); needs 3 years of location data to apply directly |
| Maharashtra separate analysis | Yes | State-level official data + blackspot counts; district/location detail needs state sources |

## 4. Required software installation

```bash
# 1. Python 3.11+ from https://www.python.org/downloads/
python --version

# 2. Create and activate a virtual environment
python -m venv saferoute_env
# Windows: saferoute_env\Scripts\activate
# macOS/Linux: source saferoute_env/bin/activate

# 3. Install project libraries
pip install pandas numpy matplotlib plotly geopandas folium scikit-learn jupyter mysql-connector-python openpyxl

# 4. MySQL Community Server 8.x from https://dev.mysql.com/downloads/mysql/
mysql --version

# 5. Power BI Desktop (Windows, free) from https://powerbi.microsoft.com/desktop/
#    Note: a .pbix file can only be saved by Power BI Desktop on Windows;
#    the project supplies the data workbook, DAX measures, theme and build guide.
```

## 5. Complete project roadmap

- **Phase 1 — Data Collection (current):** requirement analysis, source identification, download official 2024 & 2025 tables, blackspot lists, Maharashtra sources; document availability/limitations. ⏸ Awaiting confirmation.
- **Phase 2 — Data Cleaning (Python):** merge 2024/2025, deduplicate, fix state/district names, parse dates/times, validate coordinates, outliers, save cleaned CSVs.
- **Phase 3 — EDA:** totals, state/district distribution, monthly/day/time patterns, highway vs urban, weather, road surface, severity, Maharashtra deep-dive; Matplotlib/Plotly charts with findings.
- **Phase 4 — SQL/MySQL:** database `SafeRoute_IQ`; tables Accidents_2024, Accidents_2025, Locations, Road_Network, Blackspots, Risk_Predictions; analysis queries; Python–MySQL connector.
- **Phase 5 — Geospatial Analysis:** Folium India + Maharashtra maps, heatmaps, DBSCAN clusters, road-network overlay (real blackspot locations + labelled demo accident points).
- **Phase 6 — Blackspot Identification:** official MoRTH criteria where data supports it; hotspot clusters; emerging high-risk locations; investigation list. No location labelled "officially confirmed" without evidence.
- **Phase 7 — Machine Learning:** Decision Tree + Random Forest Low/Medium/High risk, leakage-safe split (train on earlier period, test on later), accuracy/precision/recall/F1/confusion matrix/ROC-AUC, plain-language explanation.
- **Phase 8 — Power BI Dashboard:** 4 pages (Overview, Geospatial Blackspot, Trend, Risk Prediction), DAX measures, step-by-step build guide.
- **Phase 9 — Documentation & Deliverables:** 19-section report, GitHub-ready structure, resume description, interview Q&A, final zip.

## 6. Initial folder structure (created)

```text
SafeRoute_IQ/
├── Dataset/
│   ├── raw/          original downloaded files (untouched)
│   ├── cleaned/      cleaned CSVs from Phase 2
│   └── reference/    boundaries, centroids, blackspot lists
├── Python/           cleaning, EDA, geospatial, ML scripts + notebooks
├── SQL/              schema + query scripts
├── Machine_Learning/ trained models + evaluation outputs
├── PowerBI/          data workbook, DAX measures, theme, build guide
├── Maps/             interactive Folium HTML maps
├── Documentation/    phase docs, methodology, data dictionary
└── Reports/          final project report
```

## 7. Phase 1 data-collection checklist

- [ ] Download data.gov.in 2024 resources (state-wise accidents/killed/injured; NH/SH/other roads; month; time; weather; junction)
- [ ] Extract Road Accidents in India 2024 report tables
- [ ] Extract Road Accidents in India 2025 report tables (state-wise + category tables)
- [ ] Save Parliament annexure PDFs (Q.914, Q.1939, Q.1227) as cross-checks
- [ ] Save blackspot sources (13,795 NH blackspots; 6,358 corridors 2023–2025)
- [ ] Find Maharashtra blackspot list with locations/coordinates
- [ ] Record every file in a data-source register (source, date, coverage, licence, limitations)

**Next step:** confirm this plan, and Phase 1 downloads/extraction begin. Phase 2 (cleaning) starts only after your confirmation.
