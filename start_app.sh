#!/bin/bash
# Kill existing processes
pkill -f uvicorn
pkill -f "vite"

# Start Backend
echo "🚀 Starting Backend (FastAPI)..."
cd /Users/furkanaskin/.gemini/antigravity/scratch/metabolic_app/backend
source venv/bin/activate
nohup uvicorn main:app --reload --port 8000 > ../backend.log 2>&1 &
echo "✅ Backend running on port 8000"

# Start Frontend
echo "🚀 Starting Frontend (React/Vite)..."
cd /Users/furkanaskin/.gemini/antigravity/scratch/metabolic_app/frontend
# Use --host to make sure it's accessible if needed, though localhost is fine
nohup npm run dev -- --host > ../frontend.log 2>&1 &
echo "✅ Frontend running on http://localhost:5173"

echo "------------------------------------------------"
echo "🌐 App is active at: http://localhost:5173"
echo "📄 Logs are in backend.log and frontend.log"
