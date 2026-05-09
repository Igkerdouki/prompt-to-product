#!/bin/bash

echo "Starting PromptToProduct..."

# Start backend
cd backend
source venv/bin/activate 2>/dev/null || python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt -q
uvicorn app.main:app --reload --port 8001 &
BACKEND_PID=$!

# Start frontend
cd ../frontend
python3 -m http.server 3000 &
FRONTEND_PID=$!

echo ""
echo "Backend running at: http://localhost:8001"
echo "Frontend running at: http://localhost:3000"
echo ""
echo "Press Ctrl+C to stop both servers"

trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null" EXIT
wait
