@echo off
title Reuniones Bautistas Historicos (Server)
cd /d "%~dp0"
set "PY="
for /f "delims=" %%P in ('where python 2^>nul') do if not defined PY set "PY=%%P"
if not defined PY if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set "PY=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if not defined PY (
    echo Python 3.10+ not found on PATH. Install Python and run: pip install -r requirements.txt
    pause
    exit /b 1
)
powershell -NoProfile -Command "try { $r = Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:8765/api/health' -TimeoutSec 2; if ($r.StatusCode -eq 200) { exit 0 } else { exit 1 } } catch { exit 1 }"
if errorlevel 1 (
    start "Reuniones BH / Alertness Meetings Server" /min "%PY%" -X utf8 "%~dp0server.py"
    timeout /t 2 /nobreak >nul
)
start "" "http://localhost:8765/?brand=bh"
