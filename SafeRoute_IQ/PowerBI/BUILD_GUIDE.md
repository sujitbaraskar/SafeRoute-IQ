# SafeRoute IQ — Power BI Dashboard Build Guide

A `.pbix` file can only be saved by **Power BI Desktop on Windows** (free download).
This package gives you everything needed to build it in about 30–45 minutes.

## Setup (5 minutes)

1. Open Power BI Desktop → **Get data → Excel workbook** → `SafeRoute_PowerBI_Data.xlsx`
2. Tick all sheets → **Load** (National_2024_2025, State_Master, State_Year, State_Centroids, Risk_Predictions_DEMO, README_Sources)
3. **View → Themes → Browse for themes** → `saferoute_theme.json`
4. **Modeling → New measure** → paste each measure from `measures.dax` one by one
5. In Model view, relate `State_Master[State_UT]` → `State_Centroids[State_UT]`

## Page 1 — India Road Accident Overview

- 4 KPI cards: India Accidents 2025 (5,03,945), India Deaths 2025 (1,84,769), India Injured 2025 (4,94,321), Deaths Growth % (+4.3%)
- Clustered column chart: National_2024_2025, Year on axis, Accidents + Persons_Killed
- Bar chart: State_Master State_UT vs Accidents_2024 (Top 10 filter), Maharashtra highlighted
- Bar chart: State_UT vs Persons_Killed_2025 (Top 10)
- Text box insight: "Tamil Nadu leads accidents; Uttar Pradesh leads deaths; Maharashtra is 3rd in deaths."

## Page 2 — Geospatial Blackspot Analysis

- Map visual: State_Centroids Latitude/Longitude, bubble size = Persons_Killed_2025, legend/tooltip = blackspots
- Bar chart: Top 10 Blackspots_on_National_Highways by state (West Bengal 1,253 first)
- Table: State, blackspots, corridors 2023–2025, deaths 2025, severity 2024
- Slicer: State_UT
- Callout card: Maharashtra Blackspots = 642, corridors 477
- Footnote: "Bubbles at state centroids (derived reference), not accident locations. Official counts: MoRTH/NHAI."

## Page 3 — Accident Trend Analysis

- Line/column: deaths 2024 vs 2025 by top states (State_Year, Year legend)
- Bar chart: Deaths_Per_100_Accidents_2024 Top 10 (Bihar 80.5 first), filter Accidents_2024 ≥ 1000
- Bar chart: Deaths_Change_2024_2025 (UP +3,087; Telangana −262)
- KPI cards: Severity 2024 (36.3), Maharashtra severity 43.5
- Note: monthly/day-night/weather visuals activate when MoRTH breakdown tables are added; do not fabricate them.

## Page 4 — Risk Prediction

- **Title must read: "Risk Prediction — DEMO model output (synthetic data)"**
- Donut chart: Risk_Predictions_DEMO Predicted_Risk count
- Table: highest High_Risk_Probability locations
- Map: Latitude/Longitude from Risk_Predictions_DEMO, legend Predicted_Risk
- Image: Machine_Learning/feature_importance.png
- KPI: High Risk Locations (DEMO) measure
- Footnote: "Model trained on synthetic demonstration data until real geocoded records are obtained. Metrics measure the pipeline, not real-world performance."

## Finish

**File → Save As → `SafeRoute_Dashboard.pbix`** in this PowerBI folder.
Optional: publish to Power BI Service for a shareable link.
