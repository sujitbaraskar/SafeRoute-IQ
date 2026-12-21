-- ============================================================
-- SafeRoute IQ — Phase 4: Analysis Queries
-- Each query is explained in one line above it.
-- ============================================================
USE SafeRoute_IQ;

-- Q1. Total accidents, deaths and injured: 2024 vs 2025 (national KPIs)
SELECT Year, Accidents, Persons_Killed, Persons_Injured,
       ROUND(Persons_Killed * 100.0 / Accidents, 1) AS Deaths_Per_100_Accidents
FROM National_Totals
ORDER BY Year;

-- Q2. Year-over-year growth percentage (2025 vs 2024)
SELECT
    ROUND((MAX(CASE WHEN Year = 2025 THEN Accidents END)
         - MAX(CASE WHEN Year = 2024 THEN Accidents END)) * 100.0
         / MAX(CASE WHEN Year = 2024 THEN Accidents END), 1) AS Accidents_Growth_Pct,
    ROUND((MAX(CASE WHEN Year = 2025 THEN Persons_Killed END)
         - MAX(CASE WHEN Year = 2024 THEN Persons_Killed END)) * 100.0
         / MAX(CASE WHEN Year = 2024 THEN Persons_Killed END), 1) AS Deaths_Growth_Pct
FROM National_Totals;

-- Q3. State-wise accidents and deaths, 2024 (ranked by accidents)
SELECT State_UT, Accidents, Persons_Killed, Deaths_Per_100_Accidents
FROM Accidents_2024
ORDER BY Accidents DESC;

-- Q4. Top 10 states by deaths, 2025
SELECT State_UT, Persons_Killed
FROM Accidents_2025
ORDER BY Persons_Killed DESC
LIMIT 10;

-- Q5. Year-wise comparison by state: deaths change 2024 -> 2025
SELECT a.State_UT,
       a.Persons_Killed AS Deaths_2024,
       b.Persons_Killed AS Deaths_2025,
       b.Persons_Killed - a.Persons_Killed AS Deaths_Change,
       ROUND((b.Persons_Killed - a.Persons_Killed) * 100.0 / a.Persons_Killed, 1)
           AS Deaths_Change_Pct
FROM Accidents_2024 a
JOIN Accidents_2025 b ON a.State_UT = b.State_UT
ORDER BY Deaths_Change DESC;

-- Q6. Fatality analysis: highest severity states, 2024 (1,000+ accidents)
SELECT State_UT, Accidents, Persons_Killed, Deaths_Per_100_Accidents
FROM Accidents_2024
WHERE Accidents >= 1000
ORDER BY Deaths_Per_100_Accidents DESC
LIMIT 10;

-- Q7. Lowest severity states, 2024 (1,000+ accidents)
SELECT State_UT, Accidents, Persons_Killed, Deaths_Per_100_Accidents
FROM Accidents_2024
WHERE Accidents >= 1000
ORDER BY Deaths_Per_100_Accidents ASC
LIMIT 5;

-- Q8. Maharashtra deep-dive: 2024 vs 2025
SELECT 'Maharashtra' AS State_UT,
       a.Accidents AS Accidents_2024, b.Accidents AS Accidents_2025,
       a.Persons_Killed AS Deaths_2024, b.Persons_Killed AS Deaths_2025,
       a.Deaths_Per_100_Accidents AS Severity_2024,
       b.Deaths_Per_100_Accidents AS Severity_2025
FROM Accidents_2024 a
JOIN Accidents_2025 b ON a.State_UT = b.State_UT
WHERE a.State_UT = 'Maharashtra';

-- Q9. Top accident-prone states by official blackspot count
SELECT State_UT, Blackspot_Count, Corridor_Count_2023_2025
FROM Blackspots
WHERE Location_Name IS NULL
ORDER BY Blackspot_Count DESC
LIMIT 10;

-- Q10. High-risk states: high deaths AND high severity (2024)
--      (above national severity 36.3 and 5,000+ deaths)
SELECT a.State_UT, a.Accidents, a.Persons_Killed,
       a.Deaths_Per_100_Accidents, b.Persons_Killed AS Deaths_2025
FROM Accidents_2024 a
JOIN Accidents_2025 b ON a.State_UT = b.State_UT
WHERE a.Deaths_Per_100_Accidents > 36.3
  AND a.Persons_Killed >= 5000
ORDER BY a.Persons_Killed DESC;

-- Q11. Share of India's deaths by state, 2025
SELECT State_UT, Persons_Killed,
       ROUND(Persons_Killed * 100.0 /
             (SELECT Persons_Killed FROM National_Totals WHERE Year = 2025), 2)
           AS Share_Of_India_Deaths_Pct
FROM Accidents_2025
ORDER BY Persons_Killed DESC;

-- Q12. Validation: state sums vs published national totals
SELECT
    (SELECT SUM(Accidents) FROM Accidents_2024)      AS Sum_State_Accidents_2024,
    (SELECT Accidents FROM National_Totals WHERE Year = 2024) AS Published_2024,
    (SELECT SUM(Persons_Killed) FROM Accidents_2025) AS Sum_State_Deaths_2025,
    (SELECT Persons_Killed FROM National_Totals WHERE Year = 2025) AS Published_2025;

-- Q13. Published vs provisional 2025 (why the series are kept separate)
SELECT p.State_UT,
       p.Persons_Killed AS Deaths_2025_Published,
       e.Persons_Killed_Provisional AS Deaths_2025_Provisional_eDAR,
       e.Persons_Killed_Provisional - p.Persons_Killed AS Difference
FROM Accidents_2025 p
JOIN Accidents_2025_Provisional_eDAR e ON p.State_UT = e.State_UT
ORDER BY ABS(Difference) DESC
LIMIT 10;

-- Q14. Monthly trends — TEMPLATE (activates when monthly breakdown
--      tables are collected; structure shown for the report)
-- SELECT Year, Month, SUM(Accidents) AS Accidents, SUM(Persons_Killed) AS Deaths
-- FROM Accidents_Monthly
-- GROUP BY Year, Month
-- ORDER BY Year, Month;
