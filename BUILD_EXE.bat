@echo off
setlocal
cd /d "%~dp0"
call SETUP.bat
if errorlevel 1 exit /b 1
".venv\Scripts\python.exe" -c "import struct; assert struct.calcsize('P') == 8, 'Python x64 is required'"
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -m pip install -r requirements-build.txt
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -m pip check
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -c "import PySide6; from PySide6.QtCore import qVersion; assert qVersion() == '6.12.1'; print('PySide6 and Qt:', PySide6.__version__, qVersion())"
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -m unittest discover -s tests -v
if errorlevel 1 goto failed
".venv\Scripts\python.exe" main.py --self-test
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -m PyInstaller --noconfirm --clean Abracatabra.spec
if errorlevel 1 goto failed
if not exist "dist\Abracatabra\Abracatabra.exe" goto failed
powershell -NoProfile -Command "$ErrorActionPreference='Stop'; $p=Start-Process -FilePath 'dist\Abracatabra\Abracatabra.exe' -ArgumentList '--self-test' -PassThru; if (-not $p.WaitForExit(60000)) { $p.Kill(); exit 1 }; exit $p.ExitCode"
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -m tools.package_release
if errorlevel 1 goto failed
echo.
echo Build complete: dist\Abracatabra\Abracatabra.exe
echo Portable ZIP: dist\Abracatabra_v1.0.3_Windows_x64.zip
echo Qt source bundle: dist\Abracatabra_v1.0.3_Qt_6.12.1_sources.zip
pause
exit /b 0
:failed
echo Build failed. Review the output above. Do not distribute an unverified build.
pause
exit /b 1
