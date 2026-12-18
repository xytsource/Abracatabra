@echo off
setlocal
cd /d "%~dp0"
call SETUP.bat
if errorlevel 1 exit /b 1
".venv\Scripts\python.exe" -m pip install -r requirements-build.txt
if errorlevel 1 goto failed
if not exist ".audit-venv\Scripts\python.exe" (
    py -3.12 -m venv .audit-venv
    if errorlevel 1 goto failed
)
".audit-venv\Scripts\python.exe" -m pip install "pip>=26.2"
if errorlevel 1 goto failed
".audit-venv\Scripts\python.exe" -m pip install pip-audit
if errorlevel 1 goto failed
".audit-venv\Scripts\python.exe" -m pip_audit --strict --path "%~dp0.venv\Lib\site-packages"
if errorlevel 1 goto failed
echo Dependency audit completed without reported known vulnerabilities.
pause
exit /b 0
:failed
echo Audit did not pass. Review findings or network errors above before publishing.
pause
exit /b 1
