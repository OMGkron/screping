#!/bin/bash
# Jalankan backend scraper Python di background.
cd "$(dirname "$0")"
nohup ./venv/bin/python -m uvicorn app:app --host 0.0.0.0 --port 8000 > backend.log 2>&1 &
disown
echo "Backend jalan di background (PID $!). Log ada di scraper/backend.log"
echo "Cek: curl http://localhost:8000/health"
