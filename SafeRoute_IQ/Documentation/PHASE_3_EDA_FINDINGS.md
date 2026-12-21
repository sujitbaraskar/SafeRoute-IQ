# SafeRoute IQ — Phase 3: EDA Findings

**Code:** `Python/eda_analysis.py` · **Notebook:** `Python/03_eda_analysis.ipynb`
**Charts:** `Reports/charts/` (8 PNGs) · **Numbers:** `Reports/eda_summary.json`
All figures are official MoRTH aggregated statistics unless labelled otherwise.

## Finding 1 — 2025 was India's deadliest year on record

Accidents rose 3.3% (4,87,707 → 5,03,945), deaths 4.3% (1,77,175 → 1,84,769) and injuries 4.9% (4,71,441 → 4,94,321). Severity worsened from 36.3 to 36.7 deaths per 100 accidents — about **506 deaths every day** in 2025, up from 485. Deaths grew faster than accidents, so crashes are not only more frequent but slightly more lethal. (Chart 01)

## Finding 2 — Accident frequency and deaths rank states differently

Tamil Nadu had the most accidents in 2024 (67,526), followed by Madhya Pradesh (56,669) and Kerala (48,834). But deaths in 2025 were led by Uttar Pradesh (27,205), then Tamil Nadu (18,503) and Maharashtra (16,030). The top 5 states account for 53.8% of 2024 accidents and 48.7% of 2025 deaths. A blackspot programme ranked only by accident count would miss where people actually die. (Charts 02, 03, 06)

## Finding 3 — The 2025 death increase is concentrated

Deaths rose in 25 states/UTs and fell in 11. Uttar Pradesh alone added 3,087 deaths (+12.8%) — about 41% of the national increase of 7,594. Madhya Pradesh (+1,185, +8.0%) and Bihar (+1,002, +10.7%) follow. The largest improvement was Telangana (−262, −3.3%), with Kerala (−108) and Himachal Pradesh (−81) also falling. (Chart 04)

## Finding 4 — Severity varies tenfold across states

Among states with 1,000+ accidents, deaths per 100 accidents in 2024 ranged from **80.5 in Bihar, 79.2 in Jharkhand and 78.5 in Punjab** down to **7.9 in Kerala** and 10.7 in Goa. A reported accident in Bihar is roughly ten times as likely to involve a death as one in Kerala. This likely mixes real risk (highway share, speeds, trauma care) with reporting completeness (states recording minor accidents more fully show lower severity). Either way, severity must be modelled alongside counts. (Chart 05)

## Finding 5 — Blackspots are widespread, not a few bad stretches

13,795 blackspots are identified on National Highways, led by West Bengal (1,253), Karnataka (1,217), Andhra Pradesh (1,202) and Telangana (1,121). The newer e-DAR-based exercise found 6,358 black-spot corridors for 2023–2025. The two counts use different methods and periods and are tracked separately. (Chart 07)

## Finding 6 — Maharashtra: 6th in accidents, 3rd in deaths

Maharashtra recorded 36,118 accidents in 2024 (rank 6) rising to 36,766 in 2025, and 15,715 deaths rising to 16,030 (rank 3, 8.68% of India's deaths). Severity is 43.5–43.6 deaths per 100 accidents, well above the national 36.3–36.7. The state has 642 identified NH blackspots and 477 black-spot corridors (2023–2025). Maharashtra's problem is severity more than frequency — exactly the pattern SafeRoute IQ's risk model is designed to surface. (Chart 08)

## What EDA cannot yet answer (data pending, not invented)

- Monthly / day-wise / time-wise patterns
- Highway vs urban road split by state (national 2025: NH 30.7% of accidents, SH 20.8%, other roads 48.5%)
- Weather and road-surface analysis
- District-wise distribution (MoRTH does not publish district figures)

These need MoRTH report breakdown tables / data.gov.in resources or per-accident records, and will be added to this phase when collected.

**Next:** Phase 4 — SQL/MySQL database, after your confirmation.
