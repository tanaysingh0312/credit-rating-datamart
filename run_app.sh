#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ -x "$ROOT_DIR/backend/.venv/bin/python" ]; then
  PY_BIN="$ROOT_DIR/backend/.venv/bin/python"
else
  PY_BIN="python3"
fi

echo "Starting FastAPI backend on http://localhost:8000..."
(cd "$ROOT_DIR/backend" && "$PY_BIN" -m uvicorn app.main:app --reload --port 8000) &
BACKEND_PID=$!

cleanup() {
  kill "$BACKEND_PID" 2>/dev/null || true
}
trap cleanup EXIT

sleep 2

echo "Starting React frontend on http://localhost:5173..."
cd "$ROOT_DIR/frontend" && npm run dev
