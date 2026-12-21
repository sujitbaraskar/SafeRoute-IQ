# SafeRoute IQ — Phase 5: Geospatial Analysis

**Code:** `Python/geospatial_analysis.py` · **Notebook:** `Python/05_geospatial_analysis.ipynb`
**Maps:** `Maps/` (interactive HTML, open in any browser)

## Maps produced

### 1. `india_deaths_blackspots_map.html` — REAL official data
State bubbles sized by persons killed in 2025, coloured by 2024 severity
(red ≥ 50, amber ≥ 36.3 national average, green below). Clicking a bubble
shows deaths 2024/2025, accidents 2024, severity, NH blackspots and
black-spot corridors. **Bubble positions are state centroids (derived
reference geography in `Dataset/reference/state_centroids.csv`), not
accident locations** — the map title says so.

### 2. `maharashtra_focus_map.html` — REAL official data
Maharashtra centred view: accidents 36,118 → 36,766, deaths 15,715 →
16,030, severity 43.5 vs India's 36.3, 642 NH blackspots, 477 corridors.
Mumbai/Pune/Nagpur shown as city reference points only. Location-level
Maharashtra blackspot coordinates are pending the official state list.

### 3. `demo_accident_heatmap_dbscan.html` — SYNTHETIC DEMONSTRATION
1,500 generated points around 10 cities (`Dataset/reference/demo_accident_points_SYNTHETIC.csv`)
verify the heatmap + DBSCAN pipeline: **11 hotspot clusters** found
(eps = 500 m haversine, min_samples = 5), 641 noise points. The map
title and popups label it DEMO. **These clusters are not real
blackspots and must never be presented as findings.**

## Why DBSCAN with eps = 500 m?

The official MoRTH blackspot definition uses an approximately 500-metre
stretch, so clustering accidents within 500 m of each other mirrors the
official geography. DBSCAN needs no pre-set number of clusters, finds
hotspots of any shape along a road, and labels isolated accidents as
noise instead of forcing them into a cluster — exactly the behaviour
blackspot detection needs. Phase 6 applies the official rule
(5 fatal/grievous accidents or 10 fatalities in 3 years) on top of
these clusters.

## Using real geocoded data later

```bash
python Python/geospatial_analysis.py --input Dataset/raw/accidents_geocoded.csv
```

The CSV needs `Latitude`, `Longitude`, `Number_of_Deaths` columns.
Coordinates outside India's bounding box are filtered, and the output
map is labelled REAL. No code changes needed.

## Pending for full geospatial depth

- Official blackspot location lists with coordinates (Maharashtra first)
- Road-network overlay (OpenStreetMap) once location points exist
- Intersection-level analysis (needs per-accident coordinates)

**Next:** Phase 6 — Blackspot Identification, after your confirmation.
