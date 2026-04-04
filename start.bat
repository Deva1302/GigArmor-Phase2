@echo off
echo Starting GigArmor Full Stack Application...
echo.

echo Starting Backend (FastAPI)...
start "GigArmor Backend" cmd /k "cd backend && .\venv\Scripts\python.exe -m uvicorn main:app --reload --port 8000"

echo Waiting for backend to start...
timeout /t 5 /nobreak > nul

echo Starting Frontend (React/Vite)...
start "GigArmor Frontend" cmd /k "cd frontend && npm run dev"

echo.
echo ========================================
echo GigArmor is starting up!
echo ========================================
echo Backend API: http://localhost:8000
echo Frontend UI: http://localhost:5173
echo API Docs: http://localhost:8000/docs
echo ========================================
echo.
echo Press any key to exit...
pause > nul