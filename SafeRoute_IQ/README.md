# SafeRoute IQ – Prediction of Indian Traffic Accident Blackspots Using Geospatial Data Analytics (2024–2025)

End-to-end Data Analytics project: official MoRTH 2024–2025 accident analysis (All India +
Maharashtra), MySQL database, Folium geospatial maps, DBSCAN hotspot detection, official-rule
blackspot identification, Decision Tree / Random Forest risk classification, and a 4-page
Power BI dashboard package.

## Data honesty rules
- Official aggregated statistics, official blackspot lists, derived geography (centroids) and
  synthetic demonstration data are labelled separately everywhere.
- Per-accident geocoded records are not publicly downloadable (e-DAR is agency-restricted);
  ML/geospatial location modules are demonstrated on synthetic data and accept real geocoded
  CSV via `--input` without code changes.
- No location is called an officially confirmed blackspot without official evidence.

## Structure
```
SafeRoute_IQ/
├── Dataset/        raw official CSVs, cleaned tables, reference (centroids, demo data)
├── Python/         cleaning, EDA, MySQL loader, geospatial, blackspot, ML + notebooks
├── SQL/            schema, inserts, 13 analysis queries
├── Machine_Learning/ trained models, metrics, predictions, blackspot outputs
├── PowerBI/        data workbook, DAX measures, theme, build guide
├── Maps/           interactive Folium HTML maps
├── Documentation/  phase docs, final report (md + docx), resume & interview Q&A
└── Reports/        EDA charts + summary JSON
```

## Quick start
```bash
pip install -r requirements.txt
python Python/data_cleaning.py
python Python/eda_analysis.py
python Python/geospatial_analysis.py
python Python/blackspot_identification.py
python Python/risk_prediction.py
mysql -u root -p < SQL/01_schema.sql
mysql -u root -p < SQL/02_insert_data.sql
```
Power BI: follow `PowerBI/BUILD_GUIDE.md`, save as `SafeRoute_Dashboard.pbix`.

## Headline findings (official data)
2025: 5,03,945 accidents, 1,84,769 deaths (+4.3%). Tamil Nadu most accidents,
Uttar Pradesh most deaths, Maharashtra 3rd in deaths (16,030), severity 43.5 vs India 36.3.
13,795 NH blackspots (Maharashtra 642); 6,358 black-spot corridors 2023–2025.
