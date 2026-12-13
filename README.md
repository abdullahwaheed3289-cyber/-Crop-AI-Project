# CropSense AI — Intelligent Crop Recommendation System

**Explainable Data Mining-Based Intelligent Crop Recommendation System**
National University of Technology (NUTECH) · CEN4003 Data Warehousing and Mining · Fall 2026

A Streamlit decision-support application that converts seven soil and environmental
parameters into a crop recommendation, shows the model's full class-probability ranking,
and explains the result with SHAP values.

**Founder & Lead Application Developer (Member 4 — Streamlit UI & Integration):**
**ABDULLAH WAHEED**

Responsibilities: project coordination, UI/UX architecture, Streamlit development, system
integration, application testing, repository management, demonstration readiness and
frontend component development.

---

## 1. Quick start

```powershell
# Windows PowerShell — from this folder
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
streamlit run app.py
```

```bash
# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
streamlit run app.py
```

Or use the convenience launchers: `run_app.bat` (Windows) / `./run_app.sh` (Unix).
Both accept `HOST` and `PORT` environment variables (defaults: `0.0.0.0` and `8501`).

Streamlit prints the URL it actually bound to (normally **http://localhost:8501**). Open that
exact URL and use `Ctrl+C` in the terminal to stop the app. `http://localhost:8501` only
works while the server is running; if the terminal shows another port because 8501 was busy,
use the printed port instead. A background server is not started automatically.

For public hosting, see `DEPLOYMENT.md` for Render (`render.yaml`), Docker (`Dockerfile`) and
Procfile-based deployment commands.

**Verified with:** Python 3.13 · Streamlit 1.49.1 · Pandas 2.x · Plotly 6.9 ·
scikit-learn 1.6.1 · joblib 1.4.2 · SHAP 0.54.1 · Pillow 11.2.1.

---

## 2. The seven pages

| Page | Purpose |
|---|---|
| **Dashboard** | Project identity, dataset-wide statistics, crop category balance, correlation heatmap and the end-to-end workflow. |
| **Crop Recommendation** | Seven validated inputs, real crop example profiles, Random Forest inference, class-probability ranking, local SHAP highlights, input summary and downloadable report. |
| **Explainable AI (SHAP)** | Mean absolute SHAP global importance, bee-swarm summary, and per-prediction positive/negative contributions for any crop class. |
| **Agricultural Data Insights** | Dataset overview, seven histograms, correlation heatmap, category donut, per-class counts, seven boxplots, schema preview and CSV download. |
| **Model Performance** | Decision Tree, K-Nearest Neighbors and Random Forest comparison with accuracy, precision, recall, F1, per-class scores and the confusion matrix. |
| **About Project** | Project context, four modules, founder profile, configurable team cards and deliverables. |
| **Help / User Guide** | Six-step quick start, parameter explanations, result/SHAP reading guide, FAQ and troubleshooting. |

The seven inputs are **N, P, K, temperature, humidity, pH and rainfall**, each with units,
tooltips, observed dataset bounds, defaults and validation.

---

## 3. Integrated artefacts

Everything displayed in the application is computed from files in this repository.

| Area | Source of truth | Used by |
|---|---|---|
| Dataset | `data/crop_recommendation.csv` — 1,000 records, 7 features, 10 balanced crop classes, 0 missing values, 0 duplicates | Data Insights, Dashboard, SHAP background sample |
| Model | `models/best_crop_model.pkl` — `RandomForestClassifier(n_estimators=100, random_state=42)` | Crop Recommendation |
| Metrics | `reports/model_metrics.json` — deterministic 800/200 stratified split (`random_state=42`) | Model Performance |
| Held-out inputs | `data/X_test.csv` — 200 rows matching the evaluation split | Verification |
| Explanations | `backend/explain.py` + `backend/shap_explainer.py` — `shap.TreeExplainer` with a 240-row background sample | Explainable AI, recommendation result |
| Source material | `docs/` — dataset analysis report, notebooks and source CSV exports | Reference |

**Verified held-out results:** Random Forest **98.0%** accuracy, Decision Tree 96.5%,
K-Nearest Neighbors 95.5%. Per-class scores and the 10 × 10 confusion matrix are stored in
`reports/model_metrics.json` and displayed on the Model Performance page.

The recommendation confidence is the selected class probability from the model. It is
statistical guidance, not a guarantee of field success. SHAP values are relative to the
model output for a selected crop class and are not universal agronomic judgements.

---

## 4. Project structure

```
crop_recommendation_system/
├── app.py                     # Entry point and page router
├── config.py                  # Feature schema, paths, examples, team, theme constants
├── requirements.txt
├── run_app.bat / run_app.sh   # Convenience launchers
├── .streamlit/config.toml     # Dark theme; automatic multipage sidebar disabled
├── assets/
│   ├── styles.css             # Dark forest-green glassmorphic design system
│   ├── icons/                 # Locally generated SVG icons
│   └── images/                # Hero, empty-state and favicon assets
├── components/                # Sidebar, headers, cards, charts, forms, result display
├── pages/                     # Seven page modules, one render() each
├── frontend/                  # Crop catalogue, validation and report builder
├── backend/                   # Dataset, prediction, evaluation and SHAP services
├── data/                      # Integrated dataset and held-out inputs
├── models/                    # Saved Random Forest model
├── reports/                   # Real evaluation metrics
├── docs/                      # Analysis report, notebooks and source data exports
├── tests/                     # Logic tests and Streamlit AppTest interaction tests
└── scripts/generate_assets.py # Regenerates local SVG assets and the PNG favicon
```

---

## 5. Backend services

| Module | Purpose |
|---|---|
| `backend/preprocessing.py` | Defensive CSV loading with case-insensitive column aliases and numeric coercion. |
| `backend/data_loader.py` | Cached dataset access, summary statistics, class profiles, correlations and label counts. |
| `backend/prediction.py` | Loads the saved pipeline, validates the seven values and returns the full probability ranking. |
| `backend/model_evaluation.py` | Reads and normalises `reports/model_metrics.json`, including per-class metrics and the confusion matrix. |
| `backend/explain.py` | SHAP explainer construction and output-shape helpers. |
| `backend/shap_explainer.py` | Cached global importance, bee-swarm data and local per-prediction contributions. |

If an artefact is missing or cannot be read, the affected page shows an honest error
message and no fabricated values.

---

## 6. Configuration

All adjustable values live in `config.py`:

- **Feature bounds, defaults and units** — `FEATURE_SPECS` (observed dataset min/max and
  central 5th–95th percentile warnings)
- **Example profiles** — `FIELD_PRESETS` (median conditions for rice, wheat and cotton)
- **Team names and roles** — `TEAM_MEMBERS` (Member 4 is ABDULLAH WAHEED, Founder & Lead
  Application Developer)
- **Repository URL** — `PROJECT_REPO_URL`
- **Paths** — overridable with `CROP_DATA_PATH`, `CROP_MODEL_PATH` and
  `CROP_EVALUATION_PATH`
- **Colours and navigation** — `COLORS`, `CHART_COLORWAY`, `NAV_PAGES`

---

## 7. Tests

```powershell
python -m unittest discover -s tests -v
```

The suite covers configuration integrity, validation, real dataset statistics, model
loading and inference, SHAP global/local explanations, report content, evaluation loading,
every chart builder, all seven pages, the seven inputs, generate/reset/clear behaviour, the
validation warning path, the input-summary toggle, downloads and SHAP navigation.
Last run: **42 tests, all passing**.

---

## 8. Troubleshooting

| Problem | Fix |
|---|---|
| `streamlit` is not recognised | Activate the virtual environment, or run `python -m streamlit run app.py`. |
| Port already in use | `streamlit run app.py --server.port 8502`. |
| Model could not be loaded | Confirm `models/best_crop_model.pkl` exists and install `scikit-learn` and `joblib` from `requirements.txt`. |
| CSV not detected | Confirm `data/crop_recommendation.csv` and the columns `N, P, K, temperature, humidity, ph, rainfall, label`. |
| Metrics unavailable | Restore `reports/model_metrics.json`. |
| SVG icons missing | Run `python scripts/generate_assets.py` from the project root. |

---

## 9. Academic context

- **Course:** CEN4003 — Data Warehousing and Mining
- **Project type:** Complex Engineering Problem (CEP) / Complex Engineering Activity (CEA)
- **Knowledge profile:** PLO-3
- **SDGs:** 9 (Industry, Innovation and Infrastructure) and 15 (Life on Land)
- **Modules:** FADP (Hassan Nisar) · CE (M. Saifullah & Sarjeel Ahmed) · UI (Member 4 — ABDULLAH WAHEED)
- **Algorithms compared:** Decision Tree, K-Nearest Neighbors, Random Forest

Founded & Developed by ABDULLAH WAHEED · NUTECH CEN4003 (Fall 2026)

The interface uses local SVG assets and a small PNG favicon. The optional Inter webfont is
loaded from Google Fonts and falls back to Segoe UI / system fonts when offline.
