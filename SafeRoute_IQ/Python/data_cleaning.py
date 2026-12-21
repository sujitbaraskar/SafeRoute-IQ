"""
SafeRoute IQ — Phase 2: Data Cleaning
=====================================
Reads the raw official datasets collected in Phase 1 (Dataset/raw/),
cleans and merges them, validates totals against published MoRTH figures,
and writes analysis-ready CSVs to Dataset/cleaned/.

Cleaning steps performed:
  1. Load 2024 and 2025 datasets
  2. Standardise state/UT names (trim, title-case, alias mapping)
  3. Remove duplicate rows
  4. Convert numeric columns safely (invalid values -> NaN, reported)
  5. Handle missing values (reported, never invented)
  6. Merge compatible datasets into one master state-year table
  7. Validate merged totals against published national totals
  8. Detect severity outliers (deaths per 100 accidents, IQR method)
  9. Create derived metrics: severity, share of India, YoY change
 10. Save cleaned CSVs + a data-quality report (JSON)

Note on coordinates: the Phase 1 official datasets are aggregated
state-level statistics and contain no latitude/longitude. Coordinate
validation (India bounding box: lat 6-38, lon 68-98) is implemented in
validate_coordinates() and will run automatically when per-accident
geocoded data is added. No coordinates are fabricated here.

Run:
    python Python/data_cleaning.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "Dataset" / "raw"
CLEAN_DIR = PROJECT_ROOT / "Dataset" / "cleaned"
CLEAN_DIR.mkdir(parents=True, exist_ok=True)

# Official published national totals used for validation (MoRTH).
PUBLISHED_TOTALS = {
    2024: {"accidents": 487707, "deaths": 177175, "injured": 471441},
    2025: {"accidents": 503945, "deaths": 184769, "injured": 494321},
}

# Alias map: inconsistent spellings -> one standard name.
STATE_ALIASES = {
    "j & k": "Jammu & Kashmir",
    "jammu and kashmir": "Jammu & Kashmir",
    "andaman": "Andaman & Nicobar Islands",
    "andaman and nicobar islands": "Andaman & Nicobar Islands",
    "dadra & nagar haveli and daman & diu": "Dadra & Nagar Haveli and Daman & Diu",
    "daman & diu": "Dadra & Nagar Haveli and Daman & Diu",
    "nct of delhi": "Delhi",
    "orissa": "Odisha",
    "uttaranchal": "Uttarakhand",
}


def standardise_state(name: str) -> str:
    """Trim, collapse spaces and map known aliases to a standard name."""
    cleaned = " ".join(str(name).strip().split())
    return STATE_ALIASES.get(cleaned.lower(), cleaned)


def clean_frame(df: pd.DataFrame, numeric_cols: list[str]) -> tuple[pd.DataFrame, dict]:
    """Standardise names, drop duplicates, coerce numerics, report issues."""
    report = {"rows_in": len(df)}
    df = df.copy()
    df["State_UT"] = df["State_UT"].map(standardise_state)
    before = len(df)
    df = df.drop_duplicates(subset=["State_UT"], keep="first")
    report["duplicate_states_removed"] = before - len(df)
    for col in numeric_cols:
        df[col] = pd.to_numeric(
            df[col].astype(str).str.replace(",", "", regex=False), errors="coerce"
        )
    report["missing_values"] = {
        col: int(df[col].isna().sum()) for col in numeric_cols if df[col].isna().any()
    }
    report["rows_out"] = len(df)
    return df, report


def validate_coordinates(df: pd.DataFrame) -> pd.DataFrame:
    """Flag rows whose latitude/longitude fall outside India's bounding box.

    Used when per-accident geocoded data is available; harmless no-op for
    aggregated datasets that have no coordinate columns.
    """
    if not {"Latitude", "Longitude"}.issubset(df.columns):
        return df
    df = df.copy()
    df["Coordinate_Valid"] = df["Latitude"].between(6, 38) & df["Longitude"].between(68, 98)
    return df


def main() -> None:
    quality: dict = {}

    # ---- 1. Load raw datasets -------------------------------------------
    accidents_2024 = pd.read_csv(RAW_DIR / "state_accidents_deaths_2024.csv")
    deaths = pd.read_csv(RAW_DIR / "state_deaths_2024_2025_published.csv")
    provisional_2025 = pd.read_csv(
        RAW_DIR / "state_accidents_deaths_2025_provisional_edar.csv"
    )
    blackspots = pd.read_csv(RAW_DIR / "blackspots_nh_by_state.csv")
    corridors = pd.read_csv(RAW_DIR / "blackspot_corridors_2023_2025_by_state.csv")

    # ---- 2. Clean each frame --------------------------------------------
    accidents_2024, quality["accidents_2024"] = clean_frame(
        accidents_2024, ["Accidents_2024", "Persons_Killed_2024"]
    )
    deaths, quality["deaths"] = clean_frame(
        deaths, ["Persons_Killed_2024", "Persons_Killed_2025"]
    )
    provisional_2025, quality["provisional_2025"] = clean_frame(
        provisional_2025,
        ["Accidents_2025_Provisional", "Persons_Killed_2025_Provisional"],
    )
    blackspots, quality["blackspots"] = clean_frame(
        blackspots, ["Blackspots_on_National_Highways"]
    )
    corridors, quality["corridors"] = clean_frame(
        corridors, ["Black_Spot_Corridors_2023_2025"]
    )

    # Corridor file groups Gujarat with Daman & Diu / Dadra & Nagar Haveli;
    # keep that grouping explicit instead of splitting invented numbers.
    corridors["State_UT"] = corridors["State_UT"].replace(
        {
            # Official corridor list groups Gujarat with Daman & Diu and
            # Dadra & Nagar Haveli (182 corridors combined). Mapped to
            # Gujarat for merging; the grouping is documented, not split.
            "Gujarat, Daman and Diu and Dadra and Nagar Haveli": "Gujarat"
        }
    )

    # ---- 3. Cross-check deaths 2024 from two independent files ----------
    check = accidents_2024.merge(
        deaths[["State_UT", "Persons_Killed_2024"]],
        on="State_UT",
        suffixes=("_file1", "_file2"),
    )
    mismatches = check[check["Persons_Killed_2024_file1"] != check["Persons_Killed_2024_file2"]]
    quality["deaths_2024_crosscheck_mismatches"] = mismatches["State_UT"].tolist()

    # ---- 4. Merge into master state table (published series) ------------
    master = accidents_2024[["State_UT", "Accidents_2024", "Persons_Killed_2024"]].merge(
        deaths[["State_UT", "Persons_Killed_2025"]], on="State_UT", how="outer"
    )
    master = master.merge(
        blackspots[["State_UT", "Blackspots_on_National_Highways"]],
        on="State_UT",
        how="left",
    )
    master = master.merge(
        corridors[["State_UT", "Black_Spot_Corridors_2023_2025"]],
        on="State_UT",
        how="left",
    )

    # Known 2025 accidents for top states + Maharashtra (published report).
    # Remaining states stay NaN (pending full Table 5.1) — never invented.
    known_accidents_2025 = {
        "Tamil Nadu": 71221,
        "Madhya Pradesh": 58183,
        "Uttar Pradesh": 50769,
        "Kerala": 49888,
        "Karnataka": 43141,
        "Maharashtra": 36766,
        "Telangana": 27236,
        "Delhi": 5689,
    }
    master["Accidents_2025"] = master["State_UT"].map(known_accidents_2025)

    # ---- 5. Derived metrics ---------------------------------------------
    master["Deaths_Per_100_Accidents_2024"] = (
        master["Persons_Killed_2024"] / master["Accidents_2024"] * 100
    ).round(1)
    master.loc[master["Accidents_2024"] == 0, "Deaths_Per_100_Accidents_2024"] = np.nan
    master["Deaths_Change_2024_2025"] = (
        master["Persons_Killed_2025"] - master["Persons_Killed_2024"]
    )
    master["Deaths_Change_Pct"] = (
        master["Deaths_Change_2024_2025"] / master["Persons_Killed_2024"] * 100
    ).round(1)
    master["Share_Of_India_Accidents_2024_Pct"] = (
        master["Accidents_2024"] / PUBLISHED_TOTALS[2024]["accidents"] * 100
    ).round(2)
    master["Share_Of_India_Deaths_2025_Pct"] = (
        master["Persons_Killed_2025"] / PUBLISHED_TOTALS[2025]["deaths"] * 100
    ).round(2)
    master["Is_Maharashtra"] = master["State_UT"] == "Maharashtra"

    # ---- 6. Severity outlier detection (IQR) ----------------------------
    severity = master["Deaths_Per_100_Accidents_2024"].dropna()
    q1, q3 = severity.quantile([0.25, 0.75])
    iqr = q3 - q1
    lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    master["Severity_Outlier"] = ~master["Deaths_Per_100_Accidents_2024"].between(
        lower, upper
    )
    master.loc[master["Deaths_Per_100_Accidents_2024"].isna(), "Severity_Outlier"] = False
    quality["severity_outliers"] = master.loc[
        master["Severity_Outlier"], ["State_UT", "Deaths_Per_100_Accidents_2024"]
    ].to_dict("records")
    quality["severity_iqr_bounds"] = [round(float(lower), 1), round(float(upper), 1)]

    # ---- 7. Validate totals against published figures -------------------
    quality["validation"] = {
        "accidents_2024_sum": int(master["Accidents_2024"].sum()),
        "accidents_2024_published": PUBLISHED_TOTALS[2024]["accidents"],
        "deaths_2024_sum": int(master["Persons_Killed_2024"].sum()),
        "deaths_2024_published": PUBLISHED_TOTALS[2024]["deaths"],
        "deaths_2025_sum": int(master["Persons_Killed_2025"].sum()),
        "deaths_2025_published": PUBLISHED_TOTALS[2025]["deaths"],
        "blackspots_sum": int(master["Blackspots_on_National_Highways"].sum(skipna=True)),
        "corridors_sum": int(master["Black_Spot_Corridors_2023_2025"].sum(skipna=True)),
        "accidents_2025_known_states": int(master["Accidents_2025"].notna().sum()),
        "states_in_master": int(len(master)),
    }

    # ---- 8. Long-format state-year table (for SQL / Power BI) -----------
    long_rows = []
    for _, row in master.iterrows():
        long_rows.append(
            {
                "State_UT": row["State_UT"],
                "Year": 2024,
                "Accidents": row["Accidents_2024"],
                "Persons_Killed": row["Persons_Killed_2024"],
                "Deaths_Per_100_Accidents": row["Deaths_Per_100_Accidents_2024"],
                "Data_Series": "Published official statistics",
            }
        )
        long_rows.append(
            {
                "State_UT": row["State_UT"],
                "Year": 2025,
                "Accidents": row["Accidents_2025"],
                "Persons_Killed": row["Persons_Killed_2025"],
                "Deaths_Per_100_Accidents": (
                    round(row["Persons_Killed_2025"] / row["Accidents_2025"] * 100, 1)
                    if pd.notna(row["Accidents_2025"]) and row["Accidents_2025"]
                    else np.nan
                ),
                "Data_Series": "Published official statistics",
            }
        )
    state_year = pd.DataFrame(long_rows).sort_values(["State_UT", "Year"])

    # Provisional series cleaned separately — never merged into published.
    provisional_clean = provisional_2025[
        ["State_UT", "Accidents_2025_Provisional", "Persons_Killed_2025_Provisional"]
    ].copy()
    provisional_clean["Deaths_Per_100_Accidents_Provisional"] = (
        provisional_clean["Persons_Killed_2025_Provisional"]
        / provisional_clean["Accidents_2025_Provisional"]
        * 100
    ).round(1)

    # Maharashtra extract for the separate state analysis.
    maharashtra = master[master["Is_Maharashtra"]].copy()

    # ---- 9. Save cleaned outputs ----------------------------------------
    master.sort_values("Persons_Killed_2025", ascending=False).to_csv(
        CLEAN_DIR / "master_state_2024_2025_cleaned.csv", index=False
    )
    state_year.to_csv(CLEAN_DIR / "state_year_2024_2025_cleaned.csv", index=False)
    provisional_clean.to_csv(
        CLEAN_DIR / "state_2025_provisional_edar_cleaned.csv", index=False
    )
    maharashtra.to_csv(CLEAN_DIR / "maharashtra_cleaned.csv", index=False)
    with open(CLEAN_DIR / "data_quality_report.json", "w", encoding="utf-8") as fh:
        json.dump(quality, fh, indent=2, ensure_ascii=False)

    print("Cleaned files written to", CLEAN_DIR)
    print(json.dumps(quality["validation"], indent=2))
    print("Severity outliers:", quality["severity_outliers"])


if __name__ == "__main__":
    main()
