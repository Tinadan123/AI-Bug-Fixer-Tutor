@echo off
REM Starts the website at http://127.0.0.1:5500
cd /d "%~dp0..\frontend"
start http://127.0.0.1:5500
python -m http.server 5500 --bind 127.0.0.1
