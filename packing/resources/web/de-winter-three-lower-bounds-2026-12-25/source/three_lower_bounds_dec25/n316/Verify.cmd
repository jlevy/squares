@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 goto python
py -3 -Bu verify.py %*
goto end
:python
python -Bu verify.py %*
:end
set result=%errorlevel%
if not "%result%"=="0" echo Check failed. See README.md for requirements.
pause
exit /b %result%
