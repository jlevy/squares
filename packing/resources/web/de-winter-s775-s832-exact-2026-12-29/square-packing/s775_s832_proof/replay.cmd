@echo off
rem Numerical search, certificates and verification for K = 28 and 29 by GPT-6.3 Astra under the direction of Joost de Winter.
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
