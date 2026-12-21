# Phase 6 — Blackspot Identification

Official rule: ~500 m stretch, 5+ fatal/grievous accidents OR 10+ fatalities in previous
3 calendar years. `Python/blackspot_identification.py` ranks official state blackspot
counts (13,795 NH; 6,358 corridors; Maharashtra 642/477) and applies the rule to DBSCAN
clusters. On synthetic demo points: 21 clusters evaluated, 10 qualify under the rule,
1 below threshold, 10 need investigation — all labelled DEMO, none are real blackspots.
Real geocoded input: `--input` flag produces candidates for official verification.
