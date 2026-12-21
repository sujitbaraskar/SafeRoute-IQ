# Phase 7 — Machine Learning

Decision Tree + Random Forest Low/Medium/High location-risk classification.
Temporal split (train 2024: 1,751 cells; test 2025: 1,768 cells) prevents leakage.
Demo-data metrics (pipeline validation only): DT accuracy 0.63, F1 0.59, ROC-AUC 0.75;
RF accuracy 0.64, F1 0.64, ROC-AUC 0.80, High-Risk precision 0.76 / recall 0.73.
Models, metrics, predictions and feature-importance chart in `Machine_Learning/`.
Retrain on real data: `python Python/risk_prediction.py --input <geocoded.csv>`.
