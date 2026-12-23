@echo off
REM One-click start for Windows: creates the environment the first time, then runs the chatbot.
cd /d "%~dp0"

if not exist venv\Scripts\python.exe (
    echo [1/3] Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo Python was not found. Install Python 3.10+ from python.org and tick "Add Python to PATH".
        pause
        exit /b 1
    )
    echo [2/3] Installing packages - needs internet only this first time...
    venv\Scripts\python.exe -m pip install --upgrade pip
    venv\Scripts\python.exe -m pip install -r requirements.txt
)

if not exist instance\chatbot.db (
    echo [3/3] Loading sample data...
    venv\Scripts\python.exe seed.py
)

echo.
echo Open http://127.0.0.1:5000 in your browser. Press CTRL+C here to stop the server.
venv\Scripts\python.exe run.py
pause
