# SafeRoute IQ — Resume Description & Interview Q&A

## Resume project description

**SafeRoute IQ – Indian Traffic Accident Blackspot Prediction (2024–2025)**
*Python · Pandas · scikit-learn · Folium/GeoPandas · MySQL · Power BI*
- Built an end-to-end analytics pipeline on official MoRTH 2024–2025 data (36 states/UTs),
  validating every dataset against published totals (2025: 5,03,945 accidents, 1,84,769 deaths).
- Performed EDA and severity analysis (deaths/100 accidents) identifying Tamil Nadu (most
  accidents), Uttar Pradesh (most deaths) and Maharashtra's above-average severity (43.5 vs 36.3).
- Designed a MySQL database (8 tables) with 13 analytical SQL queries including YoY growth,
  severity ranking and high-risk state detection.
- Created interactive Folium maps and a DBSCAN hotspot detector (500 m haversine, matching the
  official MoRTH blackspot definition) with rule-based blackspot candidate classification.
- Trained Decision Tree and Random Forest Low/Medium/High risk classifiers with leakage-safe
  temporal validation; built a 4-page Power BI dashboard package with DAX measures.
- Maintained strict data honesty: official, derived and synthetic demo data labelled separately
  throughout, since per-accident geocoded records are agency-restricted (e-DAR).

## Interview questions & answers

**1. What is a blackspot officially?**
A ~500 m road stretch with 5+ fatal/grievous-injury accidents or 10+ fatalities in the
previous three calendar years (MoRTH/NHAI protocol).

**2. Why DBSCAN instead of K-Means?**
Hotspots have arbitrary shapes along roads and their count is unknown; DBSCAN finds dense
clusters of any shape and labels isolated accidents as noise instead of forcing assignment.

**3. Why eps = 500 m?**
It mirrors the official blackspot stretch length, so clusters correspond to the geography
authorities actually use. Haversine distance gives true metres on Earth's surface.

**4. How did you prevent data leakage?**
Temporal split — train on 2024 locations, test on 2025 — and test-period deaths/injuries
are never features. History features use only earlier-period data.

**5. Why is your accuracy only ~64%?**
That is on synthetic demo data, deliberately hard because labels come from accident burden
with overlapping conditions. It validates the pipeline; real performance needs real geocoded
data. Reporting an inflated number would be dishonest.

**6. Where is the real per-accident data?**
In the government e-DAR repository, restricted to agencies. I used official published
aggregates and blackspot lists, and built the location pipeline to accept real geocoded
CSV with one flag.

**7. Most important finding?**
2025 was deadlier (deaths +4.3%, faster than accidents +3.3%); UP drove ~41% of the rise;
Maharashtra is 3rd in deaths with severity 43.5 vs India's 36.3 — severity, not frequency,
is its core problem.

**8. Why does Kerala have low severity (7.9) and Bihar high (80.5)?**
A mix of real risk (speeds, road mix, trauma care) and reporting completeness — minor
accidents are reported more completely in Kerala. That is why severity is analysed
alongside counts, never alone.

**9. Random Forest vs Decision Tree results?**
RF: accuracy 0.64, macro F1 0.64, ROC-AUC 0.80, High-Risk precision 0.76/recall 0.73.
DT: 0.63 / 0.59 / 0.75. RF generalises better across time periods.

**10. How would you productionise this?**
Scheduled ingestion of MoRTH/e-DAR extracts, PostGIS for spatial queries, model retraining
with spatial CV, Power BI Service publishing, and an API serving route risk scores.

**11. What does your SQL layer do?**
8-table MySQL schema separating published vs provisional series, generated severity column,
13 queries: KPIs, YoY, rankings, Maharashtra deep-dive, validation sums vs published totals.

**12. Biggest limitation?**
No public geocoded accident records — so location-level results are a demonstrated
pipeline, not findings. Every output is labelled accordingly.
