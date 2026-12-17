#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "=== AI-Audit Pro (AI-APM) — Local Portable Launcher ==="
if [ ! -d "$ROOT_DIR/frontend/dist" ]; then
  echo "[1/3] Building React frontend..."
  (cd "$ROOT_DIR/frontend" && npm install && npm run build)
fi

echo "[2/3] Ensuring Python dependencies..."
pip3 install --quiet -r "$ROOT_DIR/requirements.txt"

echo "[3/3] Starting AI-Audit Pro server on http://localhost:8000 ..."
cd "$ROOT_DIR/backend"
exec python3 -m uvicorn main:app --host 0.0.0.0 --port "${PORT:-8000}"
