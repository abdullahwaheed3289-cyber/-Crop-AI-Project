# Model artefacts

| File | Purpose |
|---|---|
| `best_crop_model.pkl` | Saved `RandomForestClassifier` (`n_estimators=100`, `random_state=42`) used by the Crop Recommendation page and the SHAP explainer. |

The path can be overridden with `CROP_MODEL_PATH`. `backend/prediction.py` loads the
artefact with joblib, validates the seven expected feature names and exposes
`predict_proba` for the class-probability ranking.

SHAP explanations use the same model through `shap.TreeExplainer`; no separate model or
scaler artefact is required.
