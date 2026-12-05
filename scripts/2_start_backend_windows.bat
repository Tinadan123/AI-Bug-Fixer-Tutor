@echo off
REM Starts the backend at http://127.0.0.1:5000
cd /d "%~dp0..\backend"
call venv\Scripts\activate
python app.py
pause
