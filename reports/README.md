# Evaluation results

`model_metrics.json` is the source of truth for the Model Performance page.

It contains:

- dataset metadata (1,000 rows, 7 features, 10 classes, deterministic 800/200 split)
- Decision Tree, K-Nearest Neighbors and Random Forest metrics
- the selected model (`Random Forest`)
- per-class precision, recall, F1 and support
- the 10 × 10 confusion matrix
- macro and weighted averages
- generation notes and timestamp

Verified held-out results: Random Forest 98.0% accuracy, Decision Tree 96.5%,
K-Nearest Neighbors 95.5%.

`backend/model_evaluation.py` accepts metrics as decimals (`0.97`) or percentages (`97`)
and normalises both. If the file is missing or malformed, the page shows an honest error
instead of invented values.
