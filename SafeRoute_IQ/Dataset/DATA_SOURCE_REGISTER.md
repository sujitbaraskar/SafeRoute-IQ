# Data Source Register — SafeRoute IQ (2024–2025)

Collected: 18-12-2026. Every file states its data type; layers are never merged silently.

| File (Dataset/raw/) | Rows | Coverage | Data type | Source | Verification |
|---|---|---|---|---|---|
| national_totals_2024_2025.csv | 3 | India 2024, 2025 + provisional row | Official aggregated statistics | MoRTH Road Accidents in India 2024 & 2025; Lok Sabha Q.914 | 2025: 5,03,945 / 1,84,769 / 4,94,321 |
| state_accidents_deaths_2024.csv | 36 | All states/UTs, 2024 accidents + deaths | Official aggregated statistics | Lok Sabha Q.914 Annexure-I | Sums = 4,87,707 accidents, 1,77,175 deaths ✓ |
| state_deaths_2024_2025_published.csv | 36 | All states/UTs, deaths 2024 & 2025 | Official aggregated statistics | MoRTH 2025 report Table 5.6 | 2025 sum = 1,84,769 ✓ |
| state_accidents_deaths_2025_provisional_edar.csv | 36 | All states/UTs, 2025 provisional | Provisional e-DAR (separate series) | Lok Sabha Q.914, e-DAR as of 22-07-2026 | Sums = 5,13,563 / 1,83,382 ✓ |
| blackspots_nh_by_state.csv | 34 | NH blackspots by state | Official blackspot list (counts) | Lok Sabha Q.2867, 12-12-2024 | Sum = 13,795 ✓ (Maharashtra 642) |
| blackspot_corridors_2023_2025_by_state.csv | 31 | Black-spot corridors 2023–2025 | Official, e-DAR method (separate) | Rajya Sabha Q.2013, 05-08-2026 | Sum = 6,358 ✓ (Maharashtra 477) |
| maharashtra_summary.csv | 4 | Maharashtra headline metrics | Official aggregated + blackspot | As above | Accidents 36,118 → 36,766; deaths 15,715 → 16,030 |

## Still to collect in Phase 1 (needs downloads / report-table extraction)

- [ ] State-wise **accidents 2025 (published)** full table and state-wise **injured 2024 & 2025** — from MoRTH report Tables 5.1/5.x or data.gov.in 2025 catalog when available. Top states already verified: Tamil Nadu 71,221; Madhya Pradesh 58,183; Uttar Pradesh 50,769; Kerala 49,888; Karnataka 43,141; Maharashtra 36,766.
- [ ] Monthly, day/time, weather, road-category (NH/SH/other), junction and severity breakdowns — MoRTH report tables / data.gov.in resources (free login for downloads).
- [ ] Maharashtra blackspot list with location names/chainage/coordinates (state/NHAI list).
- [ ] State/district boundary files and road network (OpenStreetMap) — reference geography for maps.
- [ ] Per-accident geocoded records — NOT publicly downloadable (e-DAR agency access); institutional request route documented in PHASE_1_DATA_COLLECTION.md.

## Rules applied

1. Published annual-report figures are primary; provisional e-DAR figures are a separate, labelled series.
2. No record, coordinate or statistic was invented; incomplete tables are listed as pending instead of being filled by guesswork.
3. Raw files are never edited in place; cleaning (Phase 2) writes to Dataset/cleaned/.
