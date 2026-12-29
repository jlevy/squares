@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
    python replay.py %*
) else (
    py -3 replay.py %*
)
set "rc=%errorlevel%"
pause
exit /b %rc%
