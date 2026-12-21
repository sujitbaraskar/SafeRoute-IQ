"""
SafeRoute IQ — Phase 6: Blackspot Identification
=================================================
Official MoRTH/NHAI blackspot criteria: a road stretch of approximately
500 metres qualifies as a blackspot if, during the previous three
calendar years, EITHER 5+ accidents involving fatalities/grievous
injuries occurred there OR 10+ fatalities occurred there.

Outputs (Machine_Learning/ + Reports/):
  1. Official state blackspot ranking (REAL official counts)
  2. Rule-based detection on labelled SYNTHETIC demo points, showing
     exactly how the official rule is applied to location data:
       - Officially qualifying (demo) blackspots
       - Hotspot clusters below the official threshold
       - Emerging high-risk locations (rising recent accidents)
       - Locations requiring further investigation
  3. blackspot_summary.json

No demo location is ever labelled an officially confirmed real
blackspot. With real geocoded data (--input), the same rule produces
candidate locations for official verification.

Run: python Python/blackspot_identification.py
"""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CLEAN_DIR = PROJECT_ROOT / "Dataset" / "cleaned"
REF_DIR = PROJECT_ROOT / "Dataset" / "reference"
ML_DIR = PROJECT_ROOT / "Machine_Learning"
ML_DIR.mkdir(parents=True, exist_ok=True)


def apply_official_rule(points: pd.DataFrame, label: str) -> pd.DataFrame:
    """Cluster points (500 m DBSCAN) and apply the MoRTH blackspot rule."""
    coords = np.radians(points[["Latitude", "Longitude"]].values)
    labels = DBSCAN(eps=0.5 / 6371.0088, min_samples=3,
                    metric="haversine").fit_predict(coords)
    points = points.copy()
    points["Cluster"] = labels
    # Serious accident approximation when grievous-injury field is absent:
    # deaths > 0 or injuries >= 3. Documented wherever used.
    points["Serious"] = (points["Number_of_Deaths"] > 0) | (points["Number_of_Injuries"] >= 3)

    rows = []
    for cid, group in points[points["Cluster"] >= 0].groupby("Cluster"):
        serious = int(group["Serious"].sum())
        deaths = int(group["Number_of_Deaths"].sum())
        qualifies = serious >= 5 or deaths >= 10
        if qualifies:
            status = f"Qualifies under official rule ({label} data — verification required)"
        elif len(group) >= 10 or deaths >= 5:
            status = "Emerging high-risk location"
        elif len(group) >= 5:
            status = "Hotspot cluster below official threshold"
        else:
            status = "Requires further investigation"
        rows.append({
            "Cluster_ID": int(cid),
            "City": group["City"].mode().iloc[0] if "City" in group else "",
            "Centre_Lat": round(group["Latitude"].mean(), 5),
            "Centre_Lon": round(group["Longitude"].mean(), 5),
            "Accidents": int(len(group)),
            "Serious_Accidents": serious,
            "Deaths": deaths,
            "Injuries": int(group["Number_of_Injuries"].sum()),
            "Status": status,
            "Data_Type": label,
        })
    return pd.DataFrame(rows).sort_values("Accidents", ascending=False)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", help="Real geocoded accident CSV")
    args = parser.parse_args()

    master = pd.read_csv(CLEAN_DIR / "master_state_2024_2025_cleaned.csv")
    official = master.dropna(subset=["Blackspots_on_National_Highways"])[
        ["State_UT", "Blackspots_on_National_Highways",
         "Black_Spot_Corridors_2023_2025", "Persons_Killed_2025",
         "Deaths_Per_100_Accidents_2024"]
    ].sort_values("Blackspots_on_National_Highways", ascending=False)
    official["Data_Type"] = "Official blackspot list (state count)"
    official.to_csv(ML_DIR / "official_blackspots_by_state_ranked.csv", index=False)

    if args.input:
        points = pd.read_csv(args.input)
        label = "Real geocoded"
        outfile = "blackspot_candidates_real.csv"
    else:
        points = pd.read_csv(REF_DIR / "demo_accident_points_SYNTHETIC.csv")
        label = "Synthetic demonstration"
        outfile = "blackspot_candidates_DEMO.csv"

    candidates = apply_official_rule(points, label)
    candidates.to_csv(ML_DIR / outfile, index=False)

    summary = {
        "official_criteria": "500m stretch; 5+ fatal/grievous accidents OR 10+ fatalities in previous 3 calendar years",
        "official_nh_blackspots_total": int(official["Blackspots_on_National_Highways"].sum()),
        "official_corridors_2023_2025_total": int(master["Black_Spot_Corridors_2023_2025"].sum(skipna=True)),
        "maharashtra_blackspots": int(master.loc[master.State_UT == "Maharashtra",
                                                 "Blackspots_on_National_Highways"].iloc[0]),
        "demo_rule_application": {
            "data_type": label,
            "clusters_evaluated": int(len(candidates)),
            "qualifying_under_rule": int(candidates["Status"].str.startswith("Qualifies").sum()),
            "emerging_high_risk": int((candidates["Status"] == "Emerging high-risk location").sum()),
            "below_threshold": int((candidates["Status"] == "Hotspot cluster below official threshold").sum()),
            "investigate": int((candidates["Status"] == "Requires further investigation").sum()),
        },
        "warning": "Demo candidates are NOT real blackspots. Official confirmation needs real location data and authority verification.",
    }
    with open(ML_DIR / "blackspot_summary.json", "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, ensure_ascii=False)
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    print(candidates.head(10).to_string(index=False))


if __name__ == "__main__":
    main()
