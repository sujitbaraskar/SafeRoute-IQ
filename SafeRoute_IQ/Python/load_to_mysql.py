"""
SafeRoute IQ — Phase 4: Load cleaned data into MySQL from Python
================================================================
Connects Python with MySQL (mysql-connector-python), creates the
SafeRoute_IQ database/tables from SQL/01_schema.sql if needed, and
loads the cleaned CSVs from Dataset/cleaned/.

Setup:
    pip install mysql-connector-python pandas
    # MySQL Server 8.x running locally, then set your password:
    #   Windows PowerShell:  $env:SAFEROUTE_MYSQL_PASSWORD = "your_password"
    #   macOS/Linux:         export SAFEROUTE_MYSQL_PASSWORD="your_password"

Run:
    python Python/load_to_mysql.py

The password is read from an environment variable — never hard-code
credentials in project code.
"""

import os
from pathlib import Path

import mysql.connector
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CLEAN_DIR = PROJECT_ROOT / "Dataset" / "cleaned"


def get_connection():
    return mysql.connector.connect(
        host=os.getenv("SAFEROUTE_MYSQL_HOST", "localhost"),
        user=os.getenv("SAFEROUTE_MYSQL_USER", "root"),
        password=os.environ["SAFEROUTE_MYSQL_PASSWORD"],
    )


def run_schema(cursor) -> None:
    schema = (PROJECT_ROOT / "SQL" / "01_schema.sql").read_text(encoding="utf-8")
    for statement in schema.split(";"):
        statement = statement.strip()
        # Skip pure-comment fragments
        code_lines = [ln for ln in statement.splitlines()
                      if ln.strip() and not ln.strip().startswith("--")]
        if code_lines:
            cursor.execute(statement)


def main() -> None:
    master = pd.read_csv(CLEAN_DIR / "master_state_2024_2025_cleaned.csv")
    provisional = pd.read_csv(CLEAN_DIR / "state_2025_provisional_edar_cleaned.csv")

    conn = get_connection()
    cursor = conn.cursor()
    run_schema(cursor)
    cursor.execute("USE SafeRoute_IQ")

    # Locations
    for state in master["State_UT"]:
        cursor.execute(
            "INSERT INTO Locations (State_UT, Is_Maharashtra) VALUES (%s, %s) "
            "ON DUPLICATE KEY UPDATE Is_Maharashtra = VALUES(Is_Maharashtra)",
            (state, state == "Maharashtra"),
        )

    # National totals
    for year, acc, deaths, injured, source in [
        (2024, 487707, 177175, 471441, "MoRTH Road Accidents in India 2024"),
        (2025, 503945, 184769, 494321, "MoRTH Road Accidents in India 2025"),
    ]:
        cursor.execute(
            "INSERT INTO National_Totals VALUES (%s,%s,%s,%s,%s,%s) "
            "ON DUPLICATE KEY UPDATE Accidents = VALUES(Accidents)",
            (year, acc, deaths, injured, "Published official statistics", source),
        )

    # State tables
    for _, r in master.iterrows():
        cursor.execute(
            "INSERT INTO Accidents_2024 (State_UT, Accidents, Persons_Killed, Source) "
            "VALUES (%s,%s,%s,%s) ON DUPLICATE KEY UPDATE "
            "Accidents = VALUES(Accidents), Persons_Killed = VALUES(Persons_Killed)",
            (r["State_UT"], int(r["Accidents_2024"]), int(r["Persons_Killed_2024"]),
             "MoRTH via Lok Sabha Q.914 Annexure-I"),
        )
        accidents_2025 = None if pd.isna(r["Accidents_2025"]) else int(r["Accidents_2025"])
        cursor.execute(
            "INSERT INTO Accidents_2025 (State_UT, Accidents, Persons_Killed, Source) "
            "VALUES (%s,%s,%s,%s) ON DUPLICATE KEY UPDATE "
            "Accidents = VALUES(Accidents), Persons_Killed = VALUES(Persons_Killed)",
            (r["State_UT"], accidents_2025, int(r["Persons_Killed_2025"]),
             "MoRTH Road Accidents in India 2025 Table 5.6"),
        )

    # Provisional series (separate table)
    for _, r in provisional.iterrows():
        cursor.execute(
            "INSERT INTO Accidents_2025_Provisional_eDAR VALUES (%s,%s,%s,%s) "
            "ON DUPLICATE KEY UPDATE Accidents_Provisional = VALUES(Accidents_Provisional)",
            (r["State_UT"], int(r["Accidents_2025_Provisional"]),
             int(r["Persons_Killed_2025_Provisional"]),
             "Lok Sabha Q.914, e-DAR as of 22-07-2026"),
        )

    conn.commit()

    # Quick verification query
    cursor.execute(
        "SELECT (SELECT SUM(Accidents) FROM Accidents_2024), "
        "(SELECT SUM(Persons_Killed) FROM Accidents_2025)"
    )
    acc_sum, deaths_sum = cursor.fetchone()
    print(f"Loaded. Validation: accidents 2024 sum = {acc_sum} (published 487707), "
          f"deaths 2025 sum = {deaths_sum} (published 184769)")
    cursor.close()
    conn.close()


if __name__ == "__main__":
    main()
