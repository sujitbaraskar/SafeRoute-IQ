-- ============================================================
-- SafeRoute IQ — Phase 4: MySQL Database Schema
-- Database: SafeRoute_IQ
-- Run in MySQL Workbench or:  mysql -u root -p < SQL/01_schema.sql
-- ============================================================

CREATE DATABASE IF NOT EXISTS SafeRoute_IQ
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE SafeRoute_IQ;

-- ------------------------------------------------------------
-- Locations: one row per state/UT (reference dimension).
-- Centroid coordinates are DERIVED reference points for map
-- placement only — they are NOT accident locations.
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS Locations (
    Location_ID     INT AUTO_INCREMENT PRIMARY KEY,
    State_UT        VARCHAR(100) NOT NULL UNIQUE,
    Region          VARCHAR(50),
    Centroid_Lat    DECIMAL(9,6),
    Centroid_Lon    DECIMAL(9,6),
    Is_Maharashtra  BOOLEAN NOT NULL DEFAULT FALSE
);

-- ------------------------------------------------------------
-- Accidents_2024 / Accidents_2025: official aggregated
-- state-level statistics (MoRTH). One row per state/UT.
-- Accidents_2025.Accidents is NULL where the published
-- state table has not been extracted yet — never estimated.
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS Accidents_2024 (
    Accident_Record_ID   INT AUTO_INCREMENT PRIMARY KEY,
    State_UT             VARCHAR(100) NOT NULL UNIQUE,
    Accidents            INT NOT NULL,
    Persons_Killed       INT NOT NULL,
    Persons_Injured      INT NULL,
    Deaths_Per_100_Accidents DECIMAL(5,1) GENERATED ALWAYS AS
        (CASE WHEN Accidents > 0 THEN Persons_Killed * 100.0 / Accidents END) STORED,
    Data_Series          VARCHAR(100) NOT NULL DEFAULT 'Published official statistics',
    Source               VARCHAR(255) NOT NULL,
    CONSTRAINT fk_acc2024_state FOREIGN KEY (State_UT)
        REFERENCES Locations (State_UT)
);

CREATE TABLE IF NOT EXISTS Accidents_2025 (
    Accident_Record_ID   INT AUTO_INCREMENT PRIMARY KEY,
    State_UT             VARCHAR(100) NOT NULL UNIQUE,
    Accidents            INT NULL,
    Persons_Killed       INT NOT NULL,
    Persons_Injured      INT NULL,
    Deaths_Per_100_Accidents DECIMAL(5,1) GENERATED ALWAYS AS
        (CASE WHEN Accidents > 0 THEN Persons_Killed * 100.0 / Accidents END) STORED,
    Data_Series          VARCHAR(100) NOT NULL DEFAULT 'Published official statistics',
    Source               VARCHAR(255) NOT NULL,
    CONSTRAINT fk_acc2025_state FOREIGN KEY (State_UT)
        REFERENCES Locations (State_UT)
);

-- Provisional e-DAR 2025: separate labelled series, never merged
-- into the published tables above.
CREATE TABLE IF NOT EXISTS Accidents_2025_Provisional_eDAR (
    State_UT             VARCHAR(100) PRIMARY KEY,
    Accidents_Provisional      INT NOT NULL,
    Persons_Killed_Provisional INT NOT NULL,
    Source               VARCHAR(255) NOT NULL,
    CONSTRAINT fk_prov2025_state FOREIGN KEY (State_UT)
        REFERENCES Locations (State_UT)
);

-- ------------------------------------------------------------
-- Road_Network: reference road data (OpenStreetMap / NHAI).
-- Populated in the geospatial phase; structure ready now.
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS Road_Network (
    Road_ID        INT AUTO_INCREMENT PRIMARY KEY,
    Road_Name      VARCHAR(150),
    Road_Type      VARCHAR(50),          -- National Highway / State Highway / Urban / Rural
    State_UT       VARCHAR(100),
    Length_KM      DECIMAL(10,2),
    Source         VARCHAR(255),
    CONSTRAINT fk_road_state FOREIGN KEY (State_UT)
        REFERENCES Locations (State_UT)
);

-- ------------------------------------------------------------
-- Blackspots: official blackspot counts by state, plus
-- location-level rows when official lists with coordinates
-- are collected. Status distinguishes officially identified
-- blackspots from model-flagged candidates — a candidate is
-- NEVER labelled officially confirmed without evidence.
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS Blackspots (
    Blackspot_ID     INT AUTO_INCREMENT PRIMARY KEY,
    State_UT         VARCHAR(100) NOT NULL,
    Location_Name    VARCHAR(200) NULL,   -- NULL for state-level count rows
    Road_Name        VARCHAR(150) NULL,
    Latitude         DECIMAL(9,6) NULL,
    Longitude        DECIMAL(9,6) NULL,
    Blackspot_Count  INT NULL,            -- for state-level aggregate rows
    Corridor_Count_2023_2025 INT NULL,
    Status           VARCHAR(50) NOT NULL DEFAULT 'Officially identified (state count)',
    Source           VARCHAR(255) NOT NULL,
    CONSTRAINT fk_blackspot_state FOREIGN KEY (State_UT)
        REFERENCES Locations (State_UT)
);

-- ------------------------------------------------------------
-- Risk_Predictions: output of the Phase 7 ML models.
-- One row per predicted location/state with model metadata,
-- so demo-model output can never be mistaken for official data.
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS Risk_Predictions (
    Prediction_ID    INT AUTO_INCREMENT PRIMARY KEY,
    State_UT         VARCHAR(100),
    Location_Name    VARCHAR(200),
    Latitude         DECIMAL(9,6),
    Longitude        DECIMAL(9,6),
    Predicted_Risk   ENUM('Low Risk','Medium Risk','High Risk') NOT NULL,
    Risk_Probability DECIMAL(5,4),
    Model_Name       VARCHAR(100) NOT NULL,
    Training_Data    VARCHAR(100) NOT NULL,  -- e.g. 'Synthetic demonstration data'
    Prediction_Date  DATE NOT NULL,
    CONSTRAINT fk_risk_state FOREIGN KEY (State_UT)
        REFERENCES Locations (State_UT)
);

-- National totals reference (for KPI validation queries)
CREATE TABLE IF NOT EXISTS National_Totals (
    Year            INT PRIMARY KEY,
    Accidents       INT NOT NULL,
    Persons_Killed  INT NOT NULL,
    Persons_Injured INT NOT NULL,
    Data_Series     VARCHAR(100) NOT NULL,
    Source          VARCHAR(255) NOT NULL
);

