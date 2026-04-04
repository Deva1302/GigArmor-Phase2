@echo off
echo GigArmor Deployment Script
echo ========================

echo.
echo Choose deployment option:
echo 1. Docker (Local)
echo 2. Build for Production
echo 3. Deploy to Vercel (Frontend)
echo 4. Deploy to Railway (Backend)
echo 5. Exit

set /p choice="Enter your choice (1-5): "

if "%choice%"=="1" goto docker
if "%choice%"=="2" goto build
if "%choice%"=="3" goto vercel
if "%choice%"=="4" goto railway
if "%choice%"=="5" goto exit

:docker
echo.
echo Building and running with Docker...
docker-compose up --build
goto end

:build
echo.
echo Building for production...
echo Building backend...
cd backend
echo Backend ready for deployment
cd ..

echo Building frontend...
cd frontend
call npm run build
echo Frontend built successfully
cd ..
goto end

:vercel
echo.
echo Deploying frontend to Vercel...
cd frontend
call npx vercel --prod
cd ..
goto end

:railway
echo.
echo Deploying backend to Railway...
cd backend
call railway up
cd ..
goto end

:exit
echo Goodbye!
goto end

:end
echo.
echo Deployment script completed.
pause