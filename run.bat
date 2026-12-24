@echo off
setlocal
cd /d "%~dp0"
set "YEAR_REVIEW_TARGET=%~1"
if not defined YEAR_REVIEW_TARGET set /p "YEAR_REVIEW_TARGET=Folder to scan (drag it here, then press Enter): "
where py >nul 2>nul
if %errorlevel%==0 (py -3 main.py) else (python main.py)
pause
