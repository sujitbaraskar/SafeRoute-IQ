"""
SafeRoute IQ — Phase 5: Geospatial Analysis
===========================================
Produces interactive Folium maps (HTML) in Maps/:

  1. india_deaths_blackspots_map.html
     REAL official data: state bubbles sized by persons killed (2025)
     and coloured by severity, with blackspot counts in popups.
     Bubble positions are state CENTROIDS (derived reference geography),
     not accident locations — this is stated on the map itself.

  2. maharashtra_focus_map.html
     REAL official Maharashtra metrics (accidents, deaths, severity,
     blackspots, corridors) centred on Maharashtra.

  3. demo_accident_heatmap_dbscan.html
     SYNTHETIC DEMONSTRATION ONLY: generated accident points around
     major cities, used to build and verify the heatmap + DBSCAN
     hotspot pipeline until real per-accident geocoded data is
     obtained. The map title and every popup say DEMO.

DBSCAN settings: haversine distance, eps = 500 metres (matching the
official blackspot stretch length), min_samples = 5.

When real geocoded accident data is available, save it as
Dataset/raw/accidents_geocoded.csv with Latitude/Longitude columns
and run:  python Python/geospatial_analysis.py --input Dataset/raw/accidents_geocoded.csv
The same heatmap/DBSCAN code then runs on real points, labelled REAL.

Run:
    python Python/geospatial_analysis.py
"""

import argparse
import json
from pathlib import Path

import folium
import numpy as np
import pandas as pd
from folium.plugins import HeatMap, MarkerCluster
from sklearn.cluster import DBSCAN

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CLEAN_DIR = PROJECT_ROOT / "Dataset" / "cleaned"
REF_DIR = PROJECT_ROOT / "Dataset" / "reference"
MAPS_DIR = PROJECT_ROOT / "Maps"
REF_DIR.mkdir(parents=True, exist_ok=True)
MAPS_DIR.mkdir(parents=True, exist_ok=True)

# State/UT centroid coordinates — derived reference geography for
# placing state-level markers. NOT accident locations.
STATE_CENTROIDS = {
    "Andhra Pradesh": (15.91, 79.74), "Arunachal Pradesh": (28.22, 94.73),
    "Assam": (26.20, 92.94), "Bihar": (25.10, 85.31),
    "Chhattisgarh": (21.28, 81.87), "Goa": (15.30, 74.12),
    "Gujarat": (22.26, 71.19), "Haryana": (29.06, 76.09),
    "Himachal Pradesh": (31.10, 77.17), "Jharkhand": (23.61, 85.28),
    "Karnataka": (15.32, 75.71), "Kerala": (10.85, 76.27),
    "Madhya Pradesh": (22.97, 78.66), "Maharashtra": (19.75, 75.71),
    "Manipur": (24.66, 93.91), "Meghalaya": (25.47, 91.37),
    "Mizoram": (23.16, 92.94), "Nagaland": (26.16, 94.56),
    "Odisha": (20.95, 85.10), "Punjab": (31.15, 75.34),
    "Rajasthan": (27.02, 74.22), "Sikkim": (27.53, 88.51),
    "Tamil Nadu": (11.13, 78.66), "Telangana": (18.11, 79.02),
    "Tripura": (23.94, 91.99), "Uttarakhand": (30.07, 79.02),
    "Uttar Pradesh": (26.85, 80.91), "West Bengal": (22.99, 87.86),
    "Andaman & Nicobar Islands": (11.74, 92.66), "Chandigarh": (30.73, 76.78),
    "Dadra & Nagar Haveli and Daman & Diu": (20.43, 72.92),
    "Delhi": (28.70, 77.10), "Jammu & Kashmir": (33.78, 76.58),
    "Ladakh": (34.15, 77.58), "Lakshadweep": (10.57, 72.64),
    "Puducherry": (11.94, 79.81),
}

DEMO_CITIES = {  # city centres for synthetic demo points only
    "Mumbai": (19.076, 72.878), "Pune": (18.520, 73.857),
    "Nagpur": (21.146, 79.088), "Delhi": (28.614, 77.209),
    "Bengaluru": (12.972, 77.594), "Chennai": (13.083, 80.270),
    "Hyderabad": (17.385, 78.487), "Kolkata": (22.573, 88.364),
    "Ahmedabad": (23.023, 72.571), "Lucknow": (26.847, 80.947),
}


def severity_color(severity: float) -> str:
    if pd.isna(severity):
        return "#94a3b8"
    if severity >= 50:
        return "#dc2626"
    if severity >= 36.3:
        return "#f59e0b"
    return "#16a34a"


def india_map(master: pd.DataFrame) -> None:
    m = folium.Map(location=[22.5, 79.5], zoom_start=5, tiles="OpenStreetMap")
    title = (
        "<h3 align='center'>SafeRoute IQ — Road deaths 2025 &amp; NH blackspots by state "
        "(official MoRTH data; bubbles at state centroids, not accident locations)</h3>"
    )
    m.get_root().html.add_child(folium.Element(title))
    for _, r in master.iterrows():
        lat, lon = STATE_CENTROIDS[r["State_UT"]]
        radius = 5 + np.sqrt(r["Persons_Killed_2025"]) / 6
        popup = (
            f"<b>{r['State_UT']}</b><br>"
            f"Deaths 2025: {int(r['Persons_Killed_2025']):,}<br>"
            f"Deaths 2024: {int(r['Persons_Killed_2024']):,}<br>"
            f"Accidents 2024: {int(r['Accidents_2024']):,}<br>"
            f"Severity 2024: {r['Deaths_Per_100_Accidents_2024']} deaths/100 accidents<br>"
            f"NH blackspots: {int(r['Blackspots_on_National_Highways']) if pd.notna(r['Blackspots_on_National_Highways']) else 'n/a'}<br>"
            f"Black-spot corridors 2023-2025: {int(r['Black_Spot_Corridors_2023_2025']) if pd.notna(r['Black_Spot_Corridors_2023_2025']) else 'n/a'}"
        )
        folium.CircleMarker(
            [lat, lon], radius=radius,
            color=severity_color(r["Deaths_Per_100_Accidents_2024"]),
            fill=True, fill_opacity=0.65,
            popup=folium.Popup(popup, max_width=300),
            tooltip=f"{r['State_UT']}: {int(r['Persons_Killed_2025']):,} deaths (2025)",
        ).add_to(m)
    m.save(MAPS_DIR / "india_deaths_blackspots_map.html")
    print("map: india_deaths_blackspots_map.html")


def maharashtra_map(master: pd.DataFrame) -> None:
    mh = master[master["State_UT"] == "Maharashtra"].iloc[0]
    m = folium.Map(location=[19.75, 75.71], zoom_start=7, tiles="OpenStreetMap")
    title = "<h3 align='center'>SafeRoute IQ — Maharashtra focus (official MoRTH data)</h3>"
    m.get_root().html.add_child(folium.Element(title))
    popup = (
        f"<b>Maharashtra</b><br>"
        f"Accidents: {int(mh['Accidents_2024']):,} (2024) → {int(mh['Accidents_2025']):,} (2025)<br>"
        f"Deaths: {int(mh['Persons_Killed_2024']):,} (2024) → {int(mh['Persons_Killed_2025']):,} (2025)<br>"
        f"Severity 2024: {mh['Deaths_Per_100_Accidents_2024']} deaths/100 accidents "
        f"(India: 36.3)<br>"
        f"NH blackspots: {int(mh['Blackspots_on_National_Highways'])}<br>"
        f"Black-spot corridors 2023-2025: {int(mh['Black_Spot_Corridors_2023_2025'])}<br>"
        f"<i>Location-level Maharashtra blackspot coordinates: pending official list.</i>"
    )
    folium.Marker([19.75, 75.71], popup=folium.Popup(popup, max_width=320),
                  tooltip="Maharashtra — click for official metrics",
                  icon=folium.Icon(color="orange", icon="info-sign")).add_to(m)
    for city in ["Mumbai", "Pune", "Nagpur"]:
        lat, lon = DEMO_CITIES[city]
        folium.CircleMarker([lat, lon], radius=6, color="#2563eb", fill=True,
                            tooltip=f"{city} (city reference point)").add_to(m)
    m.save(MAPS_DIR / "maharashtra_focus_map.html")
    print("map: maharashtra_focus_map.html")


def generate_demo_points(n: int = 1500, seed: int = 42) -> pd.DataFrame:
    """Synthetic demonstration points — NOT real accident records."""
    rng = np.random.default_rng(seed)
    cities = list(DEMO_CITIES.items())
    rows = []
    for i in range(n):
        city, (lat, lon) = cities[rng.integers(0, len(cities))]
        # Cluster most points near a few hotspots per city
        if rng.random() < 0.65:
            lat += rng.normal(0, 0.008)
            lon += rng.normal(0, 0.008)
        else:
            lat += rng.normal(0, 0.06)
            lon += rng.normal(0, 0.06)
        rows.append({
            "Accident_ID": f"DEMO-{i+1:04d}", "City": city,
            "Latitude": round(lat, 6), "Longitude": round(lon, 6),
            "Number_of_Deaths": int(rng.poisson(0.35)),
            "Number_of_Injuries": int(rng.poisson(1.4)),
            "Data_Type": "Synthetic demonstration data",
        })
    return pd.DataFrame(rows)


def heatmap_dbscan(points: pd.DataFrame, label: str, filename: str) -> dict:
    """Heatmap + DBSCAN hotspot clusters (eps 500 m, min_samples 5)."""
    coords = np.radians(points[["Latitude", "Longitude"]].values)
    eps_rad = 0.5 / 6371.0088  # 500 metres in radians
    labels = DBSCAN(eps=eps_rad, min_samples=5, metric="haversine").fit_predict(coords)
    points = points.copy()
    points["Cluster"] = labels

    m = folium.Map(location=[21.5, 79.0], zoom_start=5, tiles="OpenStreetMap")
    title = f"<h3 align='center'>SafeRoute IQ — {label} accident heatmap &amp; DBSCAN hotspots</h3>"
    m.get_root().html.add_child(folium.Element(title))
    HeatMap(points[["Latitude", "Longitude"]].values.tolist(), radius=12).add_to(m)

    clusters = points[points["Cluster"] >= 0]
    summary = []
    for cluster_id, group in clusters.groupby("Cluster"):
        centre = [group["Latitude"].mean(), group["Longitude"].mean()]
        summary.append({
            "cluster": int(cluster_id), "accidents": int(len(group)),
            "deaths": int(group["Number_of_Deaths"].sum()),
            "centre_lat": round(float(centre[0]), 5),
            "centre_lon": round(float(centre[1]), 5),
        })
        folium.CircleMarker(
            centre, radius=8, color="#dc2626", fill=True, fill_opacity=0.8,
            popup=(f"{label} hotspot cluster {cluster_id}<br>"
                   f"Accidents: {len(group)}<br>"
                   f"Deaths: {int(group['Number_of_Deaths'].sum())}"),
            tooltip=f"{label} cluster {cluster_id} ({len(group)} accidents)",
        ).add_to(m)
    m.save(MAPS_DIR / filename)
    result = {
        "label": label, "points": int(len(points)),
        "clusters_found": int(clusters["Cluster"].nunique()),
        "noise_points": int((points["Cluster"] == -1).sum()),
        "largest_clusters": sorted(summary, key=lambda s: -s["accidents"])[:5],
    }
    print("map:", filename, "| clusters:", result["clusters_found"],
          "| noise:", result["noise_points"])
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", help="Real geocoded accident CSV with Latitude/Longitude")
    args = parser.parse_args()

    master = pd.read_csv(CLEAN_DIR / "master_state_2024_2025_cleaned.csv")

    # Save centroid reference table (derived geography, labelled)
    pd.DataFrame(
        [(s, lat, lon, "Derived reference geography (state centroid)")
         for s, (lat, lon) in STATE_CENTROIDS.items()],
        columns=["State_UT", "Centroid_Lat", "Centroid_Lon", "Data_Type"],
    ).to_csv(REF_DIR / "state_centroids.csv", index=False)

    india_map(master)
    maharashtra_map(master)

    if args.input:
        points = pd.read_csv(args.input)
        points = points[points["Latitude"].between(6, 38)
                        & points["Longitude"].between(68, 98)]
        result = heatmap_dbscan(points, "REAL", "accident_heatmap_dbscan_real.html")
    else:
        demo = generate_demo_points()
        demo.to_csv(REF_DIR / "demo_accident_points_SYNTHETIC.csv", index=False)
        result = heatmap_dbscan(
            demo, "DEMO (synthetic data — not real accidents)",
            "demo_accident_heatmap_dbscan.html",
        )

    with open(MAPS_DIR / "geospatial_summary.json", "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2, ensure_ascii=False)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
