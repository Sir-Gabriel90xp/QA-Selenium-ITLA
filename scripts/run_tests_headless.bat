@echo off
REM ============================================================
REM  StockPilot - Ejecutar las 15 pruebas en modo HEADLESS
REM  Uso: scripts\run_tests_headless.bat [argumentos extra de pytest]
REM ============================================================
setlocal
cd /d "%~dp0.."

if not exist ".venv\Scripts\python.exe" (
    call "%~dp0setup.bat"
    if errorlevel 1 exit /b 1
)

".venv\Scripts\python.exe" -m pytest --headless %*
set RESULT=%ERRORLEVEL%

echo.
echo Reporte HTML: reports\report.html
echo Capturas:     reports\screenshots\
if exist "reports\report.html" start "" "reports\report.html"
endlocal & exit /b %RESULT%
