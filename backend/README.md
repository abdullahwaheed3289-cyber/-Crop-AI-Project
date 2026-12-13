# Backend services

The backend package connects the interface to the integrated dataset, saved model,
evaluation results and SHAP explainer.

| File | Purpose |
|---|---|
| `preprocessing.py` | Load and validate the cleaned dataset; case-insensitive column aliases. |
| `dataset_pipeline.py` | Port of Member 1's notebook: raw Pakistani-label CSV to cleaned English-label CSV, with parity checks. |
| `data_loader.py` | Cached dataset access, summary statistics, class profiles and correlations. |
| `prediction.py` | Load the saved Random Forest pipeline and return a full `PredictionResult`. |
| `model_evaluation.py` | Read and normalise `reports/model_metrics.json`, including per-class metrics and the confusion matrix. |
| `explain.py` | SHAP explainer construction and output-shape helpers. |
| `shap_explainer.py` | Cached global importance, bee-swarm data and local per-prediction contributions. |

## Integrity rule

No backend function returns fabricated predictions, metrics or explanations. Data comes
from `data/crop_recommendation.csv`, inference from `models/best_crop_model.pkl`, metrics
from `reports/model_metrics.json` and explanations from `shap.TreeExplainer`. If an
artefact is unavailable, the affected page shows an honest error state.
