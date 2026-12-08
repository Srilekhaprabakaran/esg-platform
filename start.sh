#!/usr/bin/env bash
set -e

mkdir -p data/uploads

uvicorn backend.server:app --host 127.0.0.1 --port 8000 &
API_PID=$!

READY=0

for i in $(seq 1 30); do
    if python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)" >/dev/null 2>&1; then
        READY=1
        break
    fi
    sleep 2
done

if [ "$READY" -ne 1 ]; then
    echo "Backend failed to start."
    kill "$API_PID" || true
    exit 1
fi

echo "Backend is ready. Starting ESG dashboard."

exec streamlit run frontend/dashboard.py \
    --server.address 0.0.0.0 \
    --server.port "${PORT:-8501}" \
    --server.headless true
