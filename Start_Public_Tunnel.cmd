@echo off
title Public HTTPS Meeting Link (Cloudflare Tunnel)
cd /d "%~dp0"
set "PY="
for /f "delims=" %%P in ('where python 2^>nul') do if not defined PY set "PY=%%P"
if not defined PY if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set "PY=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
set "CF="
for /f "delims=" %%C in ('where cloudflared 2^>nul') do if not defined CF set "CF=%%C"
if not defined CF if exist "%ProgramFiles(x86)%\cloudflared\cloudflared.exe" set "CF=%ProgramFiles(x86)%\cloudflared\cloudflared.exe"
if not defined CF if exist "%ProgramFiles%\cloudflared\cloudflared.exe" set "CF=%ProgramFiles%\cloudflared\cloudflared.exe"
if not defined PY (
    echo Python not found on PATH.
    pause
    exit /b 1
)
if not defined CF (
    echo cloudflared not found. Install from https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/
    pause
    exit /b 1
)
powershell -NoProfile -Command "try { $r = Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:8765/api/health' -TimeoutSec 2; if ($r.StatusCode -eq 200) { exit 0 } else { exit 1 } } catch { exit 1 }"
if errorlevel 1 (
    start "Reuniones BH / Alertness Meetings Server" /min "%PY%" -X utf8 "%~dp0server.py"
    timeout /t 2 /nobreak >nul
)
echo.
echo Starting public HTTPS tunnel to http://127.0.0.1:8765 ...
echo Host Admin Login is REQUIRED for creating rooms, editing schedules, recordings, and streaming settings.
echo Share the https://....trycloudflare.com URL with:
echo   1) Reuniones Bautistas Historicos:  https://^<tunnel^>/?brand=bh
echo   2) Alertness Meetings:              https://^<tunnel^>/?brand=alertness
echo Keep this window open while the meeting is running. Press Ctrl+C to end.
echo.
"%CF%" tunnel --url http://127.0.0.1:8765
