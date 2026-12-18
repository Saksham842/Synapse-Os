#!/usr/bin/env bash
set -euo pipefail
python -m uvicorn src.api.server:app --port 8000 &
(cd frontend && npm run dev) &
echo "SynapseOS Demo UI running at http://localhost:3000 (FastAPI on http://127.0.0.1:8000)"
wait
