@echo off
echo.
echo ========================================
echo   Mobile Plan Backend Server Startup
echo ========================================
echo.
cd /d "c:\Users\priyadharshini.rs\Documents\Project\mobile_plan_app"

echo [1/2] Installing Python dependencies...
python -m pip install -r requirements.txt

echo.
echo [2/2] Starting FastAPI server...
echo Server will be available at: http://127.0.0.1:8000
echo API docs at: http://127.0.0.1:8000/docs
echo.
python working_server.py

pause
