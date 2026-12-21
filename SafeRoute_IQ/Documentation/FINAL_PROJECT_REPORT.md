# SafeRoute IQ – Prediction of Indian Traffic Accident Blackspots Using Geospatial Data Analytics (2024–2025)

**Student Name:** [Your Name] · **Roll Number:** [Roll No.] · **Department:** [Department]
**College:** [College Name] · **Guide:** [Guide Name] · **Academic Year:** [Year]

---

## 1. Abstract

SafeRoute IQ is an end-to-end data analytics project that analyses official Indian road
accident data for 2024 and 2025, identifies accident-prone regions, and builds a
geospatial + machine-learning pipeline for blackspot detection and risk prediction.
Using MoRTH published statistics, the project shows India recorded 4,87,707 accidents
and 1,77,175 deaths in 2024, rising to 5,03,945 accidents and 1,84,769 deaths in 2025.
Tamil Nadu reports the most accidents while Uttar Pradesh reports the most deaths;
Maharashtra ranks third in deaths (16,030 in 2025) with severity (43.5 deaths per 100
accidents) well above the national average (36.3). Official lists identify 13,795
blackspots on National Highways (Maharashtra: 642) and 6,358 black-spot corridors from
2023–2025 e-DAR data. Because per-accident geocoded records are not publicly downloadable
(e-DAR is agency-restricted), the DBSCAN hotspot and Random Forest risk-classification
modules are built and validated on clearly labelled synthetic demonstration data, with
code that runs unchanged on real geocoded data when obtained. Deliverables include
cleaned datasets, Python EDA, MySQL database, interactive Folium maps, trained models,
and a Power BI dashboard package.

## 2. Introduction

India loses roughly 500 people every day in road accidents. Identifying *where* risk
concentrates — blackspots — is central to engineering, enforcement and emergency-response
interventions. SafeRoute IQ combines official statistics, geospatial clustering and
machine learning to move from counting accidents to locating and predicting risk.

## 3. Problem Statement

Accident data in India is published mainly as aggregated state-level statistics, while
location-level records sit in restricted systems. Analysts therefore struggle to identify
high-risk stretches, compare severity across states, and prioritise interventions.
This project addresses: (a) What do official 2024–2025 data say nationally, state-wise
and for Maharashtra? (b) Where are officially identified blackspots concentrated?
(c) How can a reproducible pipeline detect hotspots and classify location risk once
geocoded records are available — without fabricating data?

## 4. Project Objectives

1. Collect authentic 2024–2025 accident data from MoRTH/data.gov.in/NHAI sources.
2. Clean and validate the data with full source traceability.
3. Perform EDA: national, state-wise, severity and Maharashtra analysis.
4. Store and query data in MySQL.
5. Build interactive geospatial maps; detect hotspots with DBSCAN (500 m).
6. Apply the official MoRTH blackspot rule transparently.
7. Train Decision Tree and Random Forest risk classifiers (Low/Medium/High) with
   leakage-safe temporal validation.
8. Deliver a four-page Power BI dashboard and complete documentation.

## 5. Existing System

Current practice relies on annual MoRTH reports, state police summaries, and the
government e-DAR portal used by agencies for geo-tagged accident recording and blackspot
identification. Public users get aggregated tables; there is no open, all-India,
per-accident geocoded dataset, and little reproducible open-source analytics combining
statistics, GIS and ML for Indian blackspots.

## 6. Proposed System

A layered system: (1) official aggregated statistics for trustworthy analysis and
dashboards; (2) official blackspot/corridor lists for ground truth; (3) derived
geography (state centroids) for mapping, clearly labelled; (4) a geospatial/ML
pipeline (DBSCAN + rule-based blackspot criteria + Random Forest) demonstrated on
synthetic data and ready for real geocoded input via a single command-line flag.

## 7. Literature and Data Sources

- MoRTH, *Road Accidents in India 2024* and *2025* (published December 2026).
- data.gov.in state/UT highway accident resources (2021–2024).
- Lok Sabha Q.2867 (12-12-2024): 13,795 NH blackspots by state.
- Rajya Sabha Q.2013 (05-08-2026): 6,358 black-spot corridors, e-DAR 2023–2025.
- Lok Sabha Q.914 (23-07-2026): provisional e-DAR 2025 (5,13,563 accidents;
  1,83,382 deaths) — kept as a separate labelled series, never merged with published totals.
- MoRTH/NHAI blackspot protocol: ~500 m stretch with 5+ fatal/grievous accidents or
  10+ fatalities in the previous three calendar years.
- OpenStreetMap for base maps and future road-network overlay.

## 8. Technologies Used

Python, Pandas, NumPy, Matplotlib, Plotly, GeoPandas, Folium, scikit-learn (DBSCAN,
Decision Tree, Random Forest), SQL/MySQL 8, Power BI Desktop, Jupyter Notebook.

Installation:
```bash
python -m venv saferoute_env
pip install pandas numpy matplotlib plotly geopandas folium scikit-learn jupyter mysql-connector-python openpyxl
```

## 9. System Architecture

Raw official CSVs → Python cleaning/validation → cleaned master tables → three consumers:
(a) EDA charts and findings, (b) MySQL database + SQL analysis, (c) Folium maps and
Power BI workbook. In parallel, the geospatial/ML pipeline consumes geocoded accident
points (synthetic demo now, real later) → DBSCAN clusters → official-rule blackspot
candidates → location risk features → Decision Tree / Random Forest → risk predictions
for the dashboard. Data-type labels travel with every table and map.

## 10. Data Collection

Seven raw datasets were collected and verified against published totals: national totals
2024–2025; state-wise accidents/deaths 2024 (36 states/UTs); state-wise deaths
2024 vs 2025; provisional e-DAR 2025 (separate series); NH blackspots by state;
black-spot corridors 2023–2025; Maharashtra summary. Every sum matches its official
total exactly. Pending (documented, not invented): full published state-wise accidents
2025 (known for 8 states), state-wise injured, monthly/time/weather/road-type
breakdowns, Maharashtra blackspot coordinates, and per-accident geocoded records.

## 11. Data Cleaning

State names standardised (aliases mapped), duplicates removed, numerics coerced safely,
missing values reported rather than filled, and 2024 deaths cross-checked across two
independent files (zero mismatches). Derived metrics: severity, YoY change, shares.
IQR outlier scan flagged Mizoram's severity (93.2) as a small-numbers effect — flagged,
not deleted. Coordinate validation (India bounding box) is built in for geocoded data.
Provisional e-DAR data is cleaned separately and never merged into published tables.

## 12. Exploratory Data Analysis

Key findings (official data):
- 2025 was deadlier: accidents +3.3%, deaths +4.3%, injured +4.9%; severity rose
  36.3 → 36.7 deaths/100 accidents; deaths/day 485 → 506.
- Tamil Nadu leads accidents (67,526 in 2024; 71,221 in 2025); Uttar Pradesh leads
  deaths (24,118 → 27,205). UP alone contributed +3,087 deaths, ~41% of the national rise.
- Deaths rose in 25 states/UTs, fell in 11; Telangana improved most (−262).
- Severity varies tenfold: Bihar 80.5, Jharkhand 79.2, Punjab 78.5 vs Kerala 7.9 —
  reflecting real risk plus reporting completeness; severity must be modelled with counts.
- Top 5 states hold 53.8% of accidents (2024) and 48.7% of deaths (2025).
- Maharashtra: accidents 36,118 → 36,766; deaths 15,715 → 16,030 (3rd nationally);
  severity 43.5 vs India's 36.3 — its problem is severity more than frequency.
- Monthly/time/weather/district analysis is not possible from published aggregates and
  was not fabricated.

## 13. Geospatial Analysis

Three Folium maps: (1) India state bubbles sized by 2025 deaths, coloured by severity,
with blackspot popups (centroid placement labelled); (2) Maharashtra focus map;
(3) demo heatmap + DBSCAN hotspots. DBSCAN uses haversine distance with eps = 500 m
(matching the official blackspot stretch) and min_samples = 5; on 1,500 synthetic demo
points it found 11 clusters and 641 noise points. The same code accepts real geocoded
CSV input (`--input`) and labels output REAL.

## 14. Machine Learning Methodology

Blackspot identification applies the official rule to DBSCAN clusters (500 m):
qualifying / emerging high-risk / below-threshold / investigate categories; demo data
produced 10 qualifying demo clusters — explicitly not real blackspots. Risk
classification aggregates accidents into ~500 m cells, engineers condition features
(night share, highway share, bad-weather share, peak-hour share, vehicles, history),
labels cells Low/Medium/High by accident burden, and trains Decision Tree and Random
Forest with a **temporal split** (train 2024, test 2025) to prevent leakage.

## 15. Results and Findings

Official-data results are in Sections 12–13. Demo-pipeline ML results (synthetic data —
pipeline validation only): Decision Tree accuracy 0.63, macro F1 0.59, ROC-AUC 0.75;
Random Forest accuracy 0.64, macro F1 0.64, ROC-AUC 0.80, with High-Risk precision
0.76 and recall 0.73. Random Forest is the selected model. These numbers must not be
presented as real-world performance; they prove the pipeline end-to-end.

## 16. Power BI Dashboard

Four pages: India Road Accident Overview; Geospatial Blackspot Analysis; Accident
Trend Analysis; Risk Prediction (labelled DEMO). Package includes data workbook,
16 DAX measures, dark theme, and step-by-step build guide; the final `.pbix` is saved
in Power BI Desktop on Windows.

## 17. Limitations

No public per-accident geocoded dataset; 2025 state accidents incomplete in published
tables; no monthly/weather/district breakdowns yet; severity comparisons are affected
by reporting differences; ML metrics are demo-only; blackspot candidates require
official verification before any real-world claim.

## 18. Future Scope

Obtain e-DAR/police geocoded records through institutional request; add Maharashtra
blackspot coordinates and OSM road-network overlay; monthly/weather/junction analysis
from MoRTH breakdown tables; retrain models on real data with spatial cross-validation;
publish Power BI dashboard; add route-level risk scoring for travellers.

## 19. Conclusion

SafeRoute IQ delivers a complete, honest analytics system: verified official
2024–2025 analysis showing a deadlier 2025 and Maharashtra's severity problem,
official blackspot geography, and a tested geospatial/ML pipeline ready for real
location data — with every number traceable to its source and every demo result
labelled as such.

---

**Appendix:** Data source register (`Dataset/DATA_SOURCE_REGISTER.md`), phase documents
(`Documentation/PHASE_*.md`), SQL scripts (`SQL/`), model metrics
(`Machine_Learning/model_metrics.json`), maps (`Maps/`).
