@echo off
REM Run this ONE time. It creates a virtual environment and installs packages.
cd /d "%~dp0..\backend"
python -m venv venv
call venv\Scripts\activate
pip install -r requirements.txt
if not exist .env copy .env.example .env
echo.
echo Done! Now open backend\.env and paste your GROQ_API_KEY.
pause
