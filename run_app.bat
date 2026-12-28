@echo off
setlocal
echo ===================================================
echo   Starting Credit Rating Data Mart System
echo ===================================================

if exist "backend\.venv\Scripts\python.exe" (
    set "PY_BIN=.venv\Scripts\python.exe"
) else (
    set "PY_BIN=python"
)

echo Launching FastAPI Backend (http://localhost:8000)...
start "Credit Rating - Backend" cmd /k "cd backend && %PY_BIN% -m uvicorn app.main:app --reload --port 8000"

timeout /t 3 /nobreak >nul

echo Launching React Frontend (http://localhost:5173)...
start "Credit Rating - Frontend" cmd /k "cd frontend && npm run dev"

echo ===================================================
echo   System is running!
echo   - Frontend: http://localhost:5173
echo   - API Docs: http://localhost:8000/docs
echo ===================================================
pause
