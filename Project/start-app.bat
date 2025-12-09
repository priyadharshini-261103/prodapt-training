@echo off
echo 🚀 Starting Mobile Plan App Development Environment...

echo 📡 Starting FastAPI Backend...
cd mobile_plan_app
start "Backend Server" cmd /k "python working_server.py"

echo ⚛️ Starting React Frontend...
cd ../mobile-plan-frontend
start "Frontend Server" cmd /k "npm start"

echo ✅ Both servers are starting up!
echo 📡 Backend: http://localhost:8001
echo ⚛️ Frontend: http://localhost:3000
echo 📖 API Docs: http://localhost:8001/docs
echo.
echo Press any key to exit this script (servers will continue running)
pause >nul
