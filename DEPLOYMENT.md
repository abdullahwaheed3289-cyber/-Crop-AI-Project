# Cloud deployment

CropSense AI is a single Streamlit service. The pages call the `backend/` services in
process, so there is no separate REST API, frontend build step, or CORS configuration to
manage on a cloud host.

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `HOST` | `0.0.0.0` | Address Streamlit binds to. Cloud platforms need `0.0.0.0`. |
| `PORT` | `8501` | Listen port. Render, Heroku-like platforms and most containers inject this. |
| `FRONTEND_API_BASE_URL` | empty | Reserved for a future separate HTTP frontend. The current UI does not use it. |
| `CROP_DATA_PATH` | `data/crop_recommendation.csv` | Cleaned dataset used by the app. |
| `CROP_RAW_DATA_PATH` | `docs/source_data/pakistan_crop_recommendation.csv` | Raw Pakistani-label dataset used by `scripts/run_dataset_analysis.py`. |
| `CROP_MODEL_PATH` | `models/best_crop_model.pkl` | Saved Random Forest classifier. |
| `CROP_EVALUATION_PATH` | `reports/model_metrics.json` | Evaluation results. |

Relative `CROP_*` values are resolved from the project root by `config.py`. `.env.example`
documents the variables; this project does not auto-load `.env`, so set them in your shell
or in the platform dashboard.

The deployment configs also set `STREAMLIT_CLIENT_SHOW_ERROR_DETAILS=false`,
`STREAMLIT_SERVER_RUN_ON_SAVE=false` and `STREAMLIT_BROWSER_GATHER_USAGE_STATS=false`.

## Deploy to Render

1. Push the project folder (including `render.yaml`, `data/`, `models/`, `reports/` and
   `docs/source_data/`) to a GitHub repository.
2. In Render, choose **New + Blueprint** and connect that repository.
3. Render reads `render.yaml` and starts the service. The build installs
   `requirements.txt`; the start command uses the injected `PORT`.
4. Verify `https://<your-service>.onrender.com/_stcore/health` returns `ok`.
5. Open the service URL. `render.yaml` requests the `starter` plan because SHAP plus
   scikit-learn needs roughly 1 GB of memory; the 512 MB free plan can be killed during
   prediction. Starter does not sleep when idle.

For a manual Render web service, use:

```text
Build command:  python -m pip install -r requirements.txt
Start command:  streamlit run app.py --server.headless true --server.address 0.0.0.0 --server.port $PORT --server.runOnSave false
Health check:   /_stcore/health
```

## Deploy with Docker

```bash
docker build -t cropsense-ai .
docker run --rm -p 8501:8501 -e HOST=0.0.0.0 -e PORT=8501 cropsense-ai
# open http://localhost:8501 while this container is running
```

The `http://localhost:8501` address is not a permanent URL. It responds only when either the
local `streamlit run app.py` process or the Docker container is running on that port.

For a platform that injects `PORT` (PowerShell example):

```powershell
$env:PORT = "8501"
docker run -d --name cropsense -p "$env:PORT`:$env:PORT" -e HOST=0.0.0.0 -e PORT="$env:PORT" cropsense-ai
```

Push the image to your registry and deploy that image on any container platform:

```bash
docker tag cropsense-ai <registry>/cropsense-ai:latest
docker push <registry>/cropsense-ai:latest
```

## Deploy on a Procfile platform

The repository root contains a `Procfile` with the Streamlit web process. Set the platform's
Python version to 3.13, ensure `requirements.txt` is installed at build time, then push:

```bash
git push <your-platform-remote> main
```

## Verify after deployment

1. Open `/_stcore/health` and confirm it responds.
2. Load every page from the sidebar and check for error callouts.
3. On **Crop Recommendation**, load the Rice profile and generate a result; confirm the
   model probability chart and SHAP reasons appear.
4. On **Explainable AI (SHAP)**, open all three tabs.
5. Try both CSV downloads on Data Insights and the report download on the result card.
6. Check the platform logs for tracebacks. A warning about a missing ScriptRunContext only
   appears in bare test runs, not in the deployed Streamlit server.

## Notes

- The cleaned dataset, raw `pakistan_crop_recommendation.csv`, model pickle and metrics JSON
  are project files and are copied into the container/deployment by `COPY . .` or the Git
  checkout. No external dataset download is needed.
- Notebooks in `docs/notebooks/` retain Colab `/content` paths and Jupyter localhost metadata;
  they are reference material and are never imported by the running app.
- Allow at least 1 GB of memory for the model, dataset and SHAP background sample.
