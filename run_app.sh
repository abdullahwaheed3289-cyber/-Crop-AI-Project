#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

HOST="${HOST:-0.0.0.0}"
PORT="${PORT:-8501}"

if [ -x ".venv/bin/python" ]; then
  exec .venv/bin/python -m streamlit run app.py --server.address "$HOST" --server.port "$PORT"
else
  exec python3 -m streamlit run app.py --server.address "$HOST" --server.port "$PORT"
fi
