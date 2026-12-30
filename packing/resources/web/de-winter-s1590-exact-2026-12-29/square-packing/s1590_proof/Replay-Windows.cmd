@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (python -IB replay.py --threads 4) else (py -3 -IB replay.py --threads 4)
if errorlevel 1 echo Verification failed or incomplete.
pause
