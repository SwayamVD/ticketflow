@echo off
echo ========================================
echo   Backend Setup - AI Ticket System
echo ========================================
echo.

cd backend

echo [1/3] Installing Python dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo.

echo [2/3] Training ML model...
python ml\train_classifier.py
if %errorlevel% neq 0 (
    echo ERROR: Failed to train model
    pause
    exit /b 1
)
echo.

echo [3/3] Verifying artifacts...
if exist "ml\artifacts\vectorizer.pkl" (
    echo ✓ vectorizer.pkl found
) else (
    echo ✗ vectorizer.pkl NOT found
)
if exist "ml\artifacts\model.pkl" (
    echo ✓ model.pkl found
) else (
    echo ✗ model.pkl NOT found
)
echo.

echo ========================================
echo   Setup Complete!
echo ========================================
echo.
echo To start the backend:
echo   cd backend
echo   python main.py
echo.
pause
