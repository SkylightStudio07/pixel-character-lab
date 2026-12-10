@echo off
setlocal
chcp 65001 >nul
set "PYTHONUTF8=1"
cd /d "%~dp0"
"%~dp0.venv\Scripts\python.exe" build_character.py --revision v3
if errorlevel 1 goto failed
"%~dp0.venv\Scripts\python.exe" build_preview.py
if errorlevel 1 goto failed
echo Done. Open preview.html.
if /I "%~1"=="--no-pause" exit /b 0
pause
exit /b 0
:failed
echo Build failed. See the message above.
pause
exit /b 1
