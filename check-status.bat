@echo off
echo Checking GigArmor Application Status...
echo.

echo Testing Backend API...
curl -s http://localhost:8000/api/health
if %errorlevel% equ 0 (
    echo ✅ Backend is running on http://localhost:8000
) else (
    echo ❌ Backend is not responding
)

echo.
echo Testing Frontend...
curl -s -I http://localhost:5173 | find "200 OK" > nul
if %errorlevel% equ 0 (
    echo ✅ Frontend is running on http://localhost:5173
) else (
    echo ❌ Frontend is not responding
)

echo.
echo ========================================
echo Application URLs:
echo ========================================
echo Frontend: http://localhost:5173
echo Backend API: http://localhost:8000
echo API Docs: http://localhost:8000/docs
echo Health Check: http://localhost:8000/api/health
echo ========================================
echo.
pause