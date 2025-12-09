@echo off
echo Starting Mobile Plan Backend Server...
cd /d "C:\Users\priyadharshini.rs\Documents\Project\mobile_plan_app"
"C:/Program Files/Python313/python.exe" -m uvicorn working_server:app --reload --port 8000
