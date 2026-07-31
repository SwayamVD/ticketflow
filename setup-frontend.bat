@echo off
echo ========================================
echo   Frontend Setup - AI Ticket System
echo ========================================
echo.

cd frontend

echo [1/1] Installing Node.js dependencies...
call npm install
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo.

echo ========================================
echo   Setup Complete!
echo ========================================
echo.
echo To start the frontend:
echo   cd frontend
echo   npm run dev
echo.
pause
