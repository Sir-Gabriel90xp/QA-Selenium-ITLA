@echo off
REM ============================================================
REM  StockPilot - Iniciar la aplicacion web (Windows)
REM  Uso: scripts\start_app.bat [--reset-db] [--port 5000]
REM ============================================================
setlocal
cd /d "%~dp0.."

if not exist ".venv\Scripts\python.exe" (
    call "%~dp0setup.bat"
    if errorlevel 1 exit /b 1
)

echo Credenciales demo: admin / Admin123!
echo Presiona Ctrl+C para detener el servidor.
".venv\Scripts\python.exe" run.py --open %*
endlocal
