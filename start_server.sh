#!/bin/bash
cd /Users/furkanaskin/.gemini/antigravity/scratch/metabolic_app/backend

# Activate venv
source venv/bin/activate

# Install requirements (ensure sync)
pip install -r requirements.txt

# Wait for DB (simple sleep for MVP)
echo "Waiting for PostgreSQL..."
sleep 5

# Run server in background
nohup uvicorn main:app --reload --port 8000 > server.log 2>&1 &
echo $! > server.pid
echo "Server started with PID $(cat server.pid)"
