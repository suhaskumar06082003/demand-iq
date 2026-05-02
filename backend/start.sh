#!/bin/bash
# DemandIQ Backend startup — loads .env and starts uvicorn
set -a
source "$(dirname "$0")/.env"
set +a

exec python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
