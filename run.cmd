@echo off
chcp 65001 >nul

echo ========================================
echo 🚀 Rasesh IM PDF CRM Generator
echo ========================================
echo 📊 Starting server...
echo.

IF NOT EXIST venv (
    echo Creating virtual environment...
    py -3 -m venv venv
)

call venv\Scripts\activate

IF NOT EXIST venv\Lib\site-packages\flask (
    echo Installing dependencies...
    pip install -r requirements.txt
)

REM OPEN BROWSER FIRST
start "" http://localhost:5000/

REM START SERVER
python app.py

pause
