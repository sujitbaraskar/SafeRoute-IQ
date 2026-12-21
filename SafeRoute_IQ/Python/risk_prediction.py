"""
SafeRoute IQ — Phase 7: Machine Learning Risk Classification
=============================================================
Models: Decision Tree and Random Forest (scikit-learn), plus DBSCAN
hotspot clustering from Phase 5/6.

IMPORTANT DATA NOTE
-------------------
Per-accident geocoded records for India are not publicly downloadable
(e-DAR is agency-restricted), so the models are built and evaluated on
CLEARLY LABELLED SYNTHETIC DEMONSTRATION data with the exact schema
real data will have. Metrics below measure the pipeline, NOT real-world
predictive performance. The same code trains on real data unchanged:
    python Python/risk_prediction.py --input Dataset/raw/accidents_geocoded.csv

Leakage prevention: the split is TEMPORAL — train on 2024 locations,
test on 2025 locations — so future information never predicts the past.
Features describe location conditions (road type mix, night share,
weather mix, peak-hour share, vehicles); the label (Low/Medium/High
risk) comes from observed accident burden. Deaths/injuries of the test
period are never used as features.

Outputs (Machine_Learning/):
  decision_tree_model.pkl, random_forest_model.pkl
  model_metrics.json (accuracy, precision, recall, F1, ROC-AUC, confusion)
  risk_predictions.csv, feature_importance.png
"""

import argparse
import json
import pickle
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (accuracy_score, classification_report,
                             confusion_matrix, roc_auc_score)
from sklearn.preprocessing import label_binarize
from sklearn.tree import DecisionTreeClassifier

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ML_DIR = PROJECT_ROOT / "Machine_Learning"
ML_DIR.mkdir(parents=True, exist_ok=True)

CITIES = {
    "Mumbai": (19.076, 72.878), "Pune": (18.520, 73.857),
    "Nagpur": (21.146, 79.088), "Delhi": (28.614, 77.209),
    "Bengaluru": (12.972, 77.594), "Chennai": (13.083, 80.270),
    "Hyderabad": (17.385, 78.487), "Kolkata": (22.573, 88.364),
    "Ahmedabad": (23.023, 72.571), "Lucknow": (26.847, 80.947),
}
FEATURES = ["Latitude", "Longitude", "Avg_Vehicles", "Night_Share",
            "Highway_Share", "Bad_Weather_Share", "Peak_Hour_Share",
            "Accident_Count_History"]


def generate_demo_accidents(n_per_year: int = 3000, seed: int = 7) -> pd.DataFrame:
    """Synthetic demonstration accidents with the real-data schema."""
    rng = np.random.default_rng(seed)
    rows = []
    cities = list(CITIES.items())
    for year in (2024, 2025):
        for i in range(n_per_year):
            city, (lat, lon) = cities[rng.integers(0, len(cities))]
            hotspot = rng.random() < 0.6
            spread = 0.01 if hotspot else 0.07
            road = rng.choice(["Highway", "Urban", "Rural", "Expressway"],
                              p=[0.35, 0.4, 0.15, 0.1])
            night = rng.random() < 0.42
            weather = rng.choice(["Clear", "Rain", "Fog", "Cloudy"],
                                 p=[0.62, 0.18, 0.08, 0.12])
            # Higher death probability on highways at night in bad weather
            p_death = 0.10 + (0.22 if road in ("Highway", "Expressway") else 0) \
                + (0.15 if night else 0) + (0.12 if weather in ("Rain", "Fog") else 0)
            deaths = int(rng.random() < p_death) + int(rng.random() < p_death * 0.25)
            rows.append({
                "Accident_ID": f"DEMO-{year}-{i+1:04d}", "Year": year, "City": city,
                "Latitude": round(lat + rng.normal(0, spread), 6),
                "Longitude": round(lon + rng.normal(0, spread), 6),
                "Road_Type": road, "Weather_Condition": weather,
                "Light_Condition": "Night" if night else "Daylight",
                "Hour": int(rng.integers(0, 24)),
                "Number_of_Vehicles": int(rng.integers(1, 5)),
                "Number_of_Deaths": deaths,
                "Number_of_Injuries": int(rng.poisson(1.3)),
                "Data_Type": "Synthetic demonstration data",
            })
    return pd.DataFrame(rows)


def build_location_features(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate accidents into ~500 m grid cells with condition features."""
    df = df.copy()
    df["Cell_Lat"] = (df["Latitude"] / 0.005).round() * 0.005
    df["Cell_Lon"] = (df["Longitude"] / 0.005).round() * 0.005
    grouped = df.groupby(["Year", "Cell_Lat", "Cell_Lon"])
    loc = grouped.agg(
        Accident_Count=("Accident_ID", "count"),
        Deaths=("Number_of_Deaths", "sum"),
        Injuries=("Number_of_Injuries", "sum"),
        Avg_Vehicles=("Number_of_Vehicles", "mean"),
        Night_Share=("Light_Condition", lambda s: (s == "Night").mean()),
        Highway_Share=("Road_Type", lambda s: s.isin(["Highway", "Expressway"]).mean()),
        Bad_Weather_Share=("Weather_Condition", lambda s: s.isin(["Rain", "Fog"]).mean()),
        Peak_Hour_Share=("Hour", lambda s: s.isin([8, 9, 10, 17, 18, 19, 20]).mean()),
        City=("City", lambda s: s.mode().iloc[0]),
    ).reset_index().rename(columns={"Cell_Lat": "Latitude", "Cell_Lon": "Longitude"})
    # History feature: accidents in the same cell in the earlier year only
    history = loc[loc.Year == loc.Year.min()][["Latitude", "Longitude", "Accident_Count"]]
    history = history.rename(columns={"Accident_Count": "Accident_Count_History"})
    loc = loc.merge(history, on=["Latitude", "Longitude"], how="left")
    loc["Accident_Count_History"] = loc["Accident_Count_History"].fillna(0)
    # Risk label from observed burden (accidents + 2 x deaths)
    burden = loc["Accident_Count"] + 2 * loc["Deaths"]
    loc["Risk"] = pd.cut(burden, bins=[-1, 2, 6, np.inf],
                         labels=["Low Risk", "Medium Risk", "High Risk"])
    return loc


def evaluate(model, X_test, y_test, name: str) -> dict:
    pred = model.predict(X_test)
    proba = model.predict_proba(X_test)
    classes = list(model.classes_)
    y_bin = label_binarize(y_test, classes=classes)
    report = classification_report(y_test, pred, output_dict=True, zero_division=0)
    return {
        "model": name,
        "accuracy": round(float(accuracy_score(y_test, pred)), 4),
        "precision_macro": round(report["macro avg"]["precision"], 4),
        "recall_macro": round(report["macro avg"]["recall"], 4),
        "f1_macro": round(report["macro avg"]["f1-score"], 4),
        "roc_auc_ovr_macro": round(float(roc_auc_score(
            y_bin, proba, average="macro", multi_class="ovr")), 4),
        "confusion_matrix_labels": classes,
        "confusion_matrix": confusion_matrix(y_test, pred, labels=classes).tolist(),
        "per_class": {c: {k: round(report[c][k], 4)
                          for k in ("precision", "recall", "f1-score")}
                      for c in classes},
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", help="Real geocoded accident CSV")
    args = parser.parse_args()

    if args.input:
        accidents = pd.read_csv(args.input)
        data_label = "Real geocoded data"
    else:
        accidents = generate_demo_accidents()
        accidents.to_csv(PROJECT_ROOT / "Dataset" / "reference" /
                         "demo_accidents_full_SYNTHETIC.csv", index=False)
        data_label = "Synthetic demonstration data"

    locations = build_location_features(accidents)
    years = sorted(locations["Year"].unique())
    train = locations[locations.Year == years[0]]
    test = locations[locations.Year == years[-1]]
    # Leakage-safe: history feature for train rows would peek at itself;
    # zero it for training so the model learns condition-based risk.
    X_train = train[FEATURES].copy(); X_train["Accident_Count_History"] = 0
    X_test = test[FEATURES]
    y_train, y_test = train["Risk"].astype(str), test["Risk"].astype(str)

    models = {
        "Decision Tree": DecisionTreeClassifier(max_depth=8, random_state=42),
        "Random Forest": RandomForestClassifier(n_estimators=200, max_depth=14, random_state=42,
                                                n_jobs=-1),
    }
    metrics = {"data_type": data_label,
               "split": f"Temporal: train {years[0]} ({len(train)} locations), "
                        f"test {years[-1]} ({len(test)} locations)",
               "warning": "Demo metrics measure the pipeline, not real-world performance."
               if "Synthetic" in data_label else "",
               "models": []}
    for name, model in models.items():
        model.fit(X_train, y_train)
        metrics["models"].append(evaluate(model, X_test, y_test, name))
        fname = name.lower().replace(" ", "_") + "_model.pkl"
        with open(ML_DIR / fname, "wb") as fh:
            pickle.dump(model, fh)

    rf = models["Random Forest"]
    importance = pd.Series(rf.feature_importances_, index=FEATURES).sort_values()
    fig, ax = plt.subplots(figsize=(9, 5))
    importance.plot.barh(ax=ax, color="#0ea5e9")
    ax.set_title(f"Random Forest feature importance ({data_label})")
    fig.tight_layout()
    fig.savefig(ML_DIR / "feature_importance.png", dpi=150)

    predictions = test[["City", "Latitude", "Longitude", "Accident_Count",
                        "Deaths", "Risk"]].copy()
    predictions["Predicted_Risk"] = rf.predict(X_test)
    predictions["High_Risk_Probability"] = rf.predict_proba(X_test)[
        :, list(rf.classes_).index("High Risk")].round(4)
    predictions["Data_Type"] = data_label
    predictions.sort_values("High_Risk_Probability", ascending=False).to_csv(
        ML_DIR / "risk_predictions.csv", index=False)

    with open(ML_DIR / "model_metrics.json", "w", encoding="utf-8") as fh:
        json.dump(metrics, fh, indent=2, ensure_ascii=False)
    print(json.dumps(metrics, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
