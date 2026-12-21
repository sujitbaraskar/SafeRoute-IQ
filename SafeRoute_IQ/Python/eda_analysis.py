"""
SafeRoute IQ — Phase 3: Exploratory Data Analysis (EDA)
=======================================================
Analyses the cleaned official datasets from Phase 2 and produces:
  - 8 charts (PNG, Matplotlib) in Reports/charts/
  - eda_summary.json with every key number used in the findings
  - Printed findings for the console / notebook

Analyses covered with currently collected official data:
  * National totals 2024 vs 2025 (accidents, deaths, injured, severity)
  * State-wise accident distribution (2024; top states 2025)
  * State-wise deaths 2024 vs 2025 and year-over-year change
  * Accident severity (deaths per 100 accidents) by state
  * Blackspots and black-spot corridors vs deaths
  * Maharashtra-specific analysis

Not yet possible (data pending, documented — not invented):
  monthly / day / time patterns, highway vs urban split by state,
  weather and road-surface analysis. These need MoRTH report breakdown
  tables or per-accident records; the functions below are structured so
  those charts slot in when the tables are collected.

Run:
    python Python/eda_analysis.py
"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CLEAN_DIR = PROJECT_ROOT / "Dataset" / "cleaned"
CHART_DIR = PROJECT_ROOT / "Reports" / "charts"
CHART_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update(
    {"figure.figsize": (10, 5.5), "axes.titlesize": 13, "axes.labelsize": 11}
)
COLORS = {"2024": "#2563eb", "2025": "#dc2626", "mh": "#f59e0b", "bar": "#0ea5e9"}


def save(fig, name: str) -> None:
    fig.tight_layout()
    fig.savefig(CHART_DIR / name, dpi=150)
    plt.close(fig)
    print("chart:", name)


def barh(df, value, title, xlabel, filename, color=COLORS["bar"]):
    fig, ax = plt.subplots()
    colors = [COLORS["mh"] if s == "Maharashtra" else color for s in df["State_UT"]]
    ax.barh(df["State_UT"][::-1], df[value][::-1], color=colors[::-1])
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    for i, v in enumerate(df[value][::-1]):
        ax.text(v, i, f" {v:,.0f}", va="center", fontsize=9)
    ax.set_xlim(0, df[value].max() * 1.18)
    save(fig, filename)


def main() -> None:
    master = pd.read_csv(CLEAN_DIR / "master_state_2024_2025_cleaned.csv")
    summary: dict = {}

    # ---- 1. National totals 2024 vs 2025 --------------------------------
    national = {
        2024: {"accidents": 487707, "deaths": 177175, "injured": 471441},
        2025: {"accidents": 503945, "deaths": 184769, "injured": 494321},
    }
    for year, vals in national.items():
        vals["severity"] = round(vals["deaths"] / vals["accidents"] * 100, 1)
        vals["deaths_per_day"] = round(vals["deaths"] / 365)
    summary["national"] = national
    summary["national_change_pct"] = {
        k: round((national[2025][k] - national[2024][k]) / national[2024][k] * 100, 1)
        for k in ["accidents", "deaths", "injured"]
    }

    fig, ax = plt.subplots()
    metrics = ["accidents", "deaths", "injured"]
    x = range(len(metrics))
    ax.bar([i - 0.2 for i in x], [national[2024][m] for m in metrics], 0.4,
           label="2024", color=COLORS["2024"])
    ax.bar([i + 0.2 for i in x], [national[2025][m] for m in metrics], 0.4,
           label="2025", color=COLORS["2025"])
    ax.set_xticks(list(x), ["Accidents", "Persons killed", "Persons injured"])
    ax.set_title("India road accidents: 2024 vs 2025 (MoRTH official)")
    ax.legend()
    save(fig, "01_national_2024_vs_2025.png")

    # ---- 2. Top 10 states by accidents 2024 ------------------------------
    top_acc = master.nlargest(10, "Accidents_2024")
    summary["top10_accidents_2024"] = top_acc[
        ["State_UT", "Accidents_2024"]
    ].to_dict("records")
    barh(top_acc, "Accidents_2024", "Top 10 states by road accidents, 2024",
         "Accidents", "02_top10_accidents_2024.png")

    # ---- 3. Top 10 states by deaths 2025 ---------------------------------
    top_deaths = master.nlargest(10, "Persons_Killed_2025")
    summary["top10_deaths_2025"] = top_deaths[
        ["State_UT", "Persons_Killed_2025"]
    ].to_dict("records")
    barh(top_deaths, "Persons_Killed_2025", "Top 10 states by road deaths, 2025",
         "Persons killed", "03_top10_deaths_2025.png", color=COLORS["2025"])

    # ---- 4. Deaths change 2024 -> 2025 (largest rises and falls) ---------
    change = master.reindex(
        master["Deaths_Change_2024_2025"].abs().sort_values(ascending=False).index
    ).head(12).sort_values("Deaths_Change_2024_2025")
    summary["deaths_change_extremes"] = change[
        ["State_UT", "Deaths_Change_2024_2025", "Deaths_Change_Pct"]
    ].to_dict("records")
    fig, ax = plt.subplots()
    colors = [COLORS["2025"] if v > 0 else "#16a34a"
              for v in change["Deaths_Change_2024_2025"]]
    ax.barh(change["State_UT"], change["Deaths_Change_2024_2025"], color=colors)
    ax.axvline(0, color="black", linewidth=0.8)
    ax.set_title("Change in road deaths, 2024 to 2025 (largest movements)")
    ax.set_xlabel("Change in persons killed")
    save(fig, "04_deaths_change_2024_2025.png")

    # ---- 5. Severity: deaths per 100 accidents 2024 ----------------------
    severity = master.dropna(subset=["Deaths_Per_100_Accidents_2024"])
    severity = severity[severity["Accidents_2024"] >= 1000]  # avoid small-number noise
    top_sev = severity.nlargest(10, "Deaths_Per_100_Accidents_2024")
    low_sev = severity.nsmallest(5, "Deaths_Per_100_Accidents_2024")
    summary["highest_severity_2024_min1000"] = top_sev[
        ["State_UT", "Deaths_Per_100_Accidents_2024"]
    ].to_dict("records")
    summary["lowest_severity_2024_min1000"] = low_sev[
        ["State_UT", "Deaths_Per_100_Accidents_2024"]
    ].to_dict("records")
    barh(top_sev, "Deaths_Per_100_Accidents_2024",
         "Highest accident severity, 2024 (states with 1,000+ accidents)",
         "Deaths per 100 accidents", "05_severity_top10_2024.png",
         color="#7c3aed")

    # ---- 6. Accidents vs deaths scatter (severity story) -----------------
    fig, ax = plt.subplots()
    plot_df = master[master["Accidents_2024"] >= 1000]
    ax.scatter(plot_df["Accidents_2024"], plot_df["Persons_Killed_2024"],
               s=70, color=COLORS["bar"], edgecolors="white")
    for _, r in plot_df.iterrows():
        if r["State_UT"] in {"Tamil Nadu", "Uttar Pradesh", "Maharashtra",
                             "Kerala", "Madhya Pradesh", "Bihar"}:
            ax.annotate(r["State_UT"], (r["Accidents_2024"], r["Persons_Killed_2024"]),
                        fontsize=9, xytext=(5, 5), textcoords="offset points")
    ax.set_xlabel("Accidents, 2024")
    ax.set_ylabel("Persons killed, 2024")
    ax.set_title("Accidents vs deaths by state, 2024 — frequency is not severity")
    save(fig, "06_accidents_vs_deaths_2024.png")

    # ---- 7. Blackspots by state ------------------------------------------
    top_bs = master.dropna(subset=["Blackspots_on_National_Highways"]).nlargest(
        10, "Blackspots_on_National_Highways"
    )
    summary["top10_blackspots"] = top_bs[
        ["State_UT", "Blackspots_on_National_Highways"]
    ].to_dict("records")
    barh(top_bs, "Blackspots_on_National_Highways",
         "Top 10 states by identified NH blackspots (13,795 total)",
         "Blackspots on National Highways", "07_top10_blackspots.png",
         color="#334155")

    # ---- 8. Maharashtra focus --------------------------------------------
    mh = master[master["State_UT"] == "Maharashtra"].iloc[0]
    summary["maharashtra"] = {
        "accidents_2024": int(mh["Accidents_2024"]),
        "accidents_2025": int(mh["Accidents_2025"]),
        "deaths_2024": int(mh["Persons_Killed_2024"]),
        "deaths_2025": int(mh["Persons_Killed_2025"]),
        "severity_2024": float(mh["Deaths_Per_100_Accidents_2024"]),
        "severity_2025": round(mh["Persons_Killed_2025"] / mh["Accidents_2025"] * 100, 1),
        "blackspots_nh": int(mh["Blackspots_on_National_Highways"]),
        "blackspot_corridors_2023_2025": int(mh["Black_Spot_Corridors_2023_2025"]),
        "rank_accidents_2024": int((master["Accidents_2024"] > mh["Accidents_2024"]).sum() + 1),
        "rank_deaths_2025": int((master["Persons_Killed_2025"] > mh["Persons_Killed_2025"]).sum() + 1),
        "share_india_deaths_2025_pct": float(mh["Share_Of_India_Deaths_2025_Pct"]),
    }
    fig, axes = plt.subplots(1, 2, figsize=(10, 5))
    axes[0].bar(["2024", "2025"], [mh["Accidents_2024"], mh["Accidents_2025"]],
                color=[COLORS["2024"], COLORS["mh"]])
    axes[0].set_title("Maharashtra accidents")
    axes[1].bar(["2024", "2025"], [mh["Persons_Killed_2024"], mh["Persons_Killed_2025"]],
                color=[COLORS["2024"], COLORS["2025"]])
    axes[1].set_title("Maharashtra persons killed")
    fig.suptitle("Maharashtra: 2024 vs 2025")
    save(fig, "08_maharashtra_2024_vs_2025.png")

    # ---- Concentration: how much do top states account for? --------------
    summary["concentration"] = {
        "top5_states_share_accidents_2024_pct": round(
            master.nlargest(5, "Accidents_2024")["Accidents_2024"].sum()
            / national[2024]["accidents"] * 100, 1),
        "top5_states_share_deaths_2025_pct": round(
            master.nlargest(5, "Persons_Killed_2025")["Persons_Killed_2025"].sum()
            / national[2025]["deaths"] * 100, 1),
        "states_with_deaths_rising": int((master["Deaths_Change_2024_2025"] > 0).sum()),
        "states_with_deaths_falling": int((master["Deaths_Change_2024_2025"] < 0).sum()),
    }

    with open(CHART_DIR.parent / "eda_summary.json", "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, ensure_ascii=False)
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
