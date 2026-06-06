@echo off
echo ========================================
echo Starting NEUROHEAL Backend Server
echo ========================================
echo.

cd /d "%~dp0"
python -m uvicorn app:app --reload --host 0.0.0.0 --port 8000

pause

