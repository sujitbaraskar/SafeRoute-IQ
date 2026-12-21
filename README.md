# SafeRoute IQ – Prediction of Indian Traffic Accident Blackspots Using Geospatial Data Analytics (2024–2025)

End-to-end Data Analytics project analysing official Indian road accident data for
2024 and 2025 (All India + separate Maharashtra analysis), identifying accident-prone
regions and building a geospatial + machine-learning pipeline for blackspot detection
and location risk prediction.

**GitHub:** https://github.com/sujitbaraskar/SafeRoute-IQ

## Headline findings (official MoRTH data)

- **2025:** 5,03,945 accidents, 1,84,769 deaths, 4,94,321 injured
  (accidents +3.3%, deaths +4.3% vs 2024)
- **2024:** 4,87,707 accidents, 1,77,175 deaths, 4,71,441 injured
- Tamil Nadu reports the most accidents; Uttar Pradesh reports the most deaths
- Maharashtra ranks 3rd in deaths (16,030 in 2025) with severity 43.5 deaths per
  100 accidents vs India's 36.3
- **13,795** officially identified blackspots on National Highways
  (Maharashtra: 642); **6,358** black-spot corridors (e-DAR 2023–2025)

## Dashboard

- **`SafeRoute_Dashboard.html`** (repo root) — ready interactive dashboard, open in
  any browser. Four sections: India overview KPIs, geospatial blackspot map,
  trend & severity analysis, and risk prediction (labelled DEMO).
  This is an HTML dashboard for instant preview/presentation.
- **Power BI package** — inside `SafeRoute_IQ/PowerBI/`: data workbook + CSVs,
  16 DAX measures, dark theme, and a step-by-step 4-page build guide
  (`BUILD_GUIDE.md`). The `.pbix` file is built and saved in Power BI Desktop
  on Windows, since only Power BI Desktop can create that format.

## Project structure

```text
SafeRoute-IQ/
├── SafeRoute_Dashboard.html   # ready HTML dashboard (browser preview)
└── SafeRoute_IQ/
    ├── Dataset/               # raw official CSVs, cleaned tables, reference data
    ├── Python/                # cleaning, EDA, MySQL loader, geospatial, blackspot, ML
    ├── SQL/                   # MySQL schema, inserts, 13 analysis queries
    ├── Machine_Learning/      # trained models, metrics, predictions
    ├── PowerBI/               # workbook/CSVs, DAX measures, theme, build guide
    ├── Maps/                  # interactive Folium HTML maps
    ├── Documentation/         # phase docs, final report, resume & interview Q&A
    └── Reports/               # EDA charts + summary JSON
```

## Technologies

Python · Pandas · NumPy · Matplotlib · Plotly · GeoPandas · Folium ·
scikit-learn (DBSCAN, Decision Tree, Random Forest) · MySQL · Power BI · Jupyter

## Quick start

```bash
cd SafeRoute_IQ
pip install -r requirements.txt
python Python/data_cleaning.py
python Python/eda_analysis.py
python Python/geospatial_analysis.py
python Python/blackspot_identification.py
python Python/risk_prediction.py
mysql -u root -p < SQL/01_schema.sql
mysql -u root -p < SQL/02_insert_data.sql
mysql -u root -p SafeRoute_IQ < SQL/03_analysis_queries.sql
```

## Data honesty

- Official aggregated statistics, official blackspot lists, derived geography
  (state centroids) and synthetic demonstration data are labelled separately
  everywhere in this project.
- Per-accident geocoded records for India are not publicly downloadable
  (the government e-DAR repository is agency-restricted), so the DBSCAN hotspot
  and Random Forest risk modules are demonstrated on clearly labelled synthetic
  data. The same code accepts real geocoded CSV input via `--input` with no
  code changes.
- No location is called an officially confirmed blackspot without official
  evidence. Official blackspot criteria (MoRTH/NHAI): ~500 m stretch with
  5+ fatal/grievous accidents or 10+ fatalities in the previous three
  calendar years.
- ML demo metrics (Random Forest: accuracy 0.64, macro F1 0.64, ROC-AUC 0.80)
  validate the pipeline only; they are not real-world performance claims.

## Sources

- MoRTH, *Road Accidents in India 2024* and *2025*
- data.gov.in state/UT highway accident resources
- Lok Sabha Q.2867 (NH blackspots by state), Rajya Sabha Q.2013
  (black-spot corridors 2023–2025)
- Provisional e-DAR 2025 figures kept as a separate labelled series
