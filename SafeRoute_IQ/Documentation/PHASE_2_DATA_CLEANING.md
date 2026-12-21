# SafeRoute IQ — Phase 2: Data Cleaning

**Code:** `Python/data_cleaning.py` · **Notebook:** `Python/02_data_cleaning.ipynb`
**Run:** `python Python/data_cleaning.py` (from the SafeRoute_IQ folder)

## What the cleaning pipeline does (beginner-friendly)

1. **Load** the five raw CSVs collected in Phase 1 from `Dataset/raw/`. Raw files are never edited — cleaning always writes new files.
2. **Standardise state names** — extra spaces are trimmed and known aliases mapped to one spelling (e.g. "J & K" → "Jammu & Kashmir", "Orissa" → "Odisha"), so merges don't silently drop states.
3. **Remove duplicates** — one row per state/UT is enforced in every file.
4. **Convert numbers safely** — commas are stripped and values converted with `pd.to_numeric(errors="coerce")`; anything invalid becomes NaN and is counted in the quality report instead of crashing or being guessed.
5. **Cross-check** — 2024 deaths appear in two independent files; the pipeline verifies they agree state by state (result: **zero mismatches**).
6. **Merge** accidents 2024 + deaths 2024/2025 + blackspots + corridors into one master table of all 36 states/UTs. The provisional e-DAR 2025 series is cleaned **separately** and never merged into published figures.
7. **Derived metrics** — deaths per 100 accidents (severity), deaths change 2024→2025 (count and %), each state's share of India's accidents/deaths, and a Maharashtra flag for the separate state analysis.
8. **Outlier detection** — severity values outside the IQR bounds are flagged, not deleted. One flag: **Mizoram, 93.2 deaths per 100 accidents** (110 deaths / 118 accidents) — a small-numbers effect worth noting in EDA, not an error.
9. **Validate totals** — merged sums are compared with published MoRTH national totals.
10. **Save** cleaned CSVs and a JSON data-quality report to `Dataset/cleaned/`.

## Validation results (all exact matches)

| Check | Cleaned sum | Published | Status |
|---|---|---|---|
| Accidents 2024 | 4,87,707 | 4,87,707 | ✓ |
| Deaths 2024 | 1,77,175 | 1,77,175 | ✓ |
| Deaths 2025 | 1,84,769 | 1,84,769 | ✓ |
| NH blackspots | 13,795 | 13,795 | ✓ |
| Black-spot corridors 2023–2025 | 6,358 | 6,358 | ✓ |

## Cleaned outputs

| File | Contents |
|---|---|
| `master_state_2024_2025_cleaned.csv` | 36 states/UTs: accidents/deaths 2024, deaths 2025, known accidents 2025 (8 states), blackspots, corridors, severity, YoY change, shares, outlier flag |
| `state_year_2024_2025_cleaned.csv` | Long format (one row per state-year) — ready for SQL and Power BI |
| `state_2025_provisional_edar_cleaned.csv` | Provisional e-DAR 2025, kept as a separate labelled series |
| `maharashtra_cleaned.csv` | Maharashtra extract for the separate state analysis |
| `data_quality_report.json` | Rows in/out, duplicates removed, missing values, cross-checks, outliers, validation |

## Honest limitations carried forward

- **Accidents 2025 by state** is known for 8 states (Tamil Nadu, Madhya Pradesh, Uttar Pradesh, Kerala, Karnataka, Maharashtra, Telangana, Delhi); the rest are NaN until the full published Table 5.1 is extracted. Nothing was estimated.
- **No latitude/longitude** exists in aggregated official data. `validate_coordinates()` in the script checks India's bounding box (lat 6–38, lon 68–98) and will activate automatically when per-accident geocoded data is added.
- **Date/time columns** similarly arrive with per-accident or monthly-breakdown data; the cleaning structure already handles them when collected.
- Corridor data groups Gujarat with Daman & Diu / Dadra & Nagar Haveli (182 combined); mapped to Gujarat for merging and documented, not split by guesswork.

**Next:** Phase 3 — Exploratory Data Analysis, after your confirmation.
