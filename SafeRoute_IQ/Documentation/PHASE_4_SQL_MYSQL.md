# SafeRoute IQ — Phase 4: SQL / MySQL Database

## Files

| File | Purpose |
|---|---|
| `SQL/01_schema.sql` | Creates database `SafeRoute_IQ` and all tables |
| `SQL/02_insert_data.sql` | Loads official data (generated from cleaned CSVs, 196 lines) |
| `SQL/03_analysis_queries.sql` | 13 analysis queries + monthly-trend template, each explained |
| `Python/load_to_mysql.py` | Python ↔ MySQL connector loader (password via environment variable) |

## Tables created

- **Locations** — 36 states/UTs reference dimension (centroid columns reserved for derived map points, clearly not accident locations)
- **Accidents_2024 / Accidents_2025** — official state-level accidents & deaths, with a generated severity column (deaths per 100 accidents). 2025 accidents are NULL where the published table is pending — never estimated
- **Accidents_2025_Provisional_eDAR** — provisional series in its own table, so it can never contaminate published figures
- **Road_Network** — structure ready for OpenStreetMap/NHAI road data (geospatial phase)
- **Blackspots** — official state counts now; location-level rows (name, road, lat/lon, status) when official lists are collected. Status field prevents model candidates being labelled officially confirmed
- **Risk_Predictions** — Phase 7 model output with model name + training-data label on every row
- **National_Totals** — published KPIs for validation queries

## How to run

```bash
# Option A: MySQL command line
mysql -u root -p < SQL/01_schema.sql
mysql -u root -p < SQL/02_insert_data.sql
mysql -u root -p SafeRoute_IQ < SQL/03_analysis_queries.sql

# Option B: Python loader (creates schema + loads cleaned CSVs)
pip install mysql-connector-python pandas
export SAFEROUTE_MYSQL_PASSWORD="your_password"   # Windows: $env:SAFEROUTE_MYSQL_PASSWORD="..."
python Python/load_to_mysql.py
```

## Queries included

National KPIs and YoY growth; state-wise accidents/deaths; deaths change 2024→2025 by state; highest/lowest severity; Maharashtra deep-dive; top blackspot states; high-risk states (high deaths **and** above-national severity — returns UP, Maharashtra, Rajasthan, Bihar, Andhra Pradesh, Gujarat, Chhattisgarh, West Bengal, Odisha); share of India's deaths; validation sums vs published totals; published vs provisional comparison; monthly-trend template for when breakdown data arrives.

## Verification

Query logic was executed against the cleaned data before delivery: top deaths rise = Uttar Pradesh +3,087; top severity = Bihar 80.5; validation sums = 4,87,707 accidents (2024) and 1,84,769 deaths (2025), matching published MoRTH totals exactly. The scripts target MySQL 8.x; run them on your machine where MySQL is installed.

**Next:** Phase 5 — Geospatial Analysis (Folium maps + DBSCAN), after your confirmation.
