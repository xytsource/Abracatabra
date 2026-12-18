@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    py -3.14 -m venv .venv
    if errorlevel 1 goto failed
)
".venv\Scripts\python.exe" -m tools.build_environment
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -m pip install "pip>=26.2"
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -m tools.qt_bundle
if errorlevel 1 goto failed
echo Setup complete.
exit /b 0
:failed
echo Setup failed. Use a fresh project folder, Python 3.14.11 or newer 3.14.x x64 and check the output above.
pause
exit /b 1
