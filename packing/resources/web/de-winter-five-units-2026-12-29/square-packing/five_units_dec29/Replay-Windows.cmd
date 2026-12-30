@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (set "PYTHON=python") else (set "PYTHON=py -3")
%PYTHON% -IB tests.py
if errorlevel 1 goto failed
%PYTHON% -IB check.py --mode all-new --threads 2
if errorlevel 1 goto failed
echo All selected checks passed.
pause
exit /b 0
:failed
echo Check did not complete successfully. Read the message above.
pause
exit /b 1
