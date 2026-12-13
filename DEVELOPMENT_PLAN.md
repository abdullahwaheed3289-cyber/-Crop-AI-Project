# Development Plan — Integrated Build

## Project

**Explainable Data Mining-Based Intelligent Crop Recommendation System**
National University of Technology (NUTECH) — CEN4003 Data Warehousing and Mining — Fall 2026

## Current scope

The application is fully integrated. It uses the real cleaned dataset, the saved Random
Forest classifier, the held-out evaluation metrics and model-generated SHAP explanations.
There are no synthetic previews, demo predictions or placeholder metrics.

## Architecture

```
app.py                  Application entry point and router
config.py               Central configuration (features, paths, team, theme constants)
assets/                 Local CSS, SVG images and icons
pages/                  Seven page modules (render functions)
components/             Reusable UI: sidebar, header, cards, charts, forms, results
frontend/               Crop catalogue, validation and report generation
backend/                Dataset, prediction, evaluation and SHAP services
data/ models/ reports/  Integrated dataset, saved model and evaluation metrics
docs/                   Analysis report, notebooks and source data exports
tests/                  Logic and Streamlit AppTest checks
```

## Completed phases

- [x] Phase 1 — Read CEP brief and inspect workspace
- [x] Phase 2 — Scaffold folders, configuration, assets and design system
- [x] Phase 3 — Validation, report generation and data services
- [x] Phase 4 — Reusable components and sidebar navigation
- [x] Phase 5 — Dashboard, Crop Recommendation and SHAP pages
- [x] Phase 6 — Data Insights, Model Performance, About and User Guide pages
- [x] Phase 7 — Documentation, requirements and integration notes
- [x] Phase 8 — Real dataset, model, metrics and SHAP integration
- [x] Phase 9 — Automated tests, runtime checks, fixes and ZIP package

## Key design decisions

1. **Custom router in `app.py`.** Streamlit's automatic multipage sidebar is disabled in
   `.streamlit/config.toml` so the application keeps one consistent, branded sidebar.
2. **Real artefacts only.** Prediction, dataset statistics, metrics and SHAP values come
   from files in the repository. Missing artefacts produce honest errors, not invented
   values.
3. **Honest interpretation.** Confidence is a class probability; SHAP direction is
   relative to the selected crop's model output; recommendations are decision support,
   not agronomic guarantees.
4. **Configurable agricultural ranges.** Observed dataset bounds, central percentile
   warnings, defaults and example profiles live in `config.py`.
5. **Deterministic evaluation.** Metrics use an 80/20 stratified split with
   `random_state=42`; `data/X_test.csv` matches the held-out partition.

## Definition of done

- `streamlit run app.py` starts without errors.
- All seven pages render, all charts display, and all navigation works.
- All seven inputs appear with units, tooltips, defaults and validation.
- Generate, reset, clear-result, input-summary, download-report and SHAP-navigation
  interactions work against the real model.
- Global and local SHAP explanations are generated from the saved Random Forest.
- Model Performance shows the real comparison, per-class scores and confusion matrix.
- README, requirements, integration notes and ZIP package are delivered.
