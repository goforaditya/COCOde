@echo off
echo ================================
echo   Refabtor Local - Starting...
echo ================================
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
    echo.
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate

REM Install/update dependencies
echo Installing dependencies...
pip install -r requirements.txt >nul 2>&1

REM Start the application
echo.
echo Starting Refabtor Local...
echo.
echo The application will open in your browser at http://localhost:5000
echo Backend API running at http://localhost:8000
echo.
echo Press Ctrl+C to stop the application.
echo.

python frontend\ui.py

pause
