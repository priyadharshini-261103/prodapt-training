#!/bin/bash

# Mobile Plan App Startup Script
echo "🚀 Starting Mobile Plan App Development Environment..."

# Start backend server
echo "📡 Starting FastAPI Backend..."
cd mobile_plan_app
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

# Wait a moment for backend to start
sleep 3

# Start frontend development server
echo "⚛️ Starting React Frontend..."
cd ../mobile-plan-frontend
npm start &
FRONTEND_PID=$!

echo "✅ Both servers are starting up!"
echo "📡 Backend: http://localhost:8000"
echo "⚛️ Frontend: http://localhost:3000"
echo "📖 API Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop both servers"

# Wait for user to stop
wait $BACKEND_PID $FRONTEND_PID
