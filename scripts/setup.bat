@echo off
REM ============================================================
REM  StockPilot - Instalacion del entorno (Windows)
REM  Crea el entorno virtual .venv e instala las dependencias.
REM ============================================================
setlocal
cd /d "%~dp0.."

where python >nul 2>nul
if errorlevel 1 (
    echo [ERROR] No se encontro Python. Instala Python 3.10 o superior y marca "Add python.exe to PATH".
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo [1/2] Creando entorno virtual .venv ...
    python -m venv .venv
    if errorlevel 1 (
        echo [ERROR] No se pudo crear el entorno virtual.
        exit /b 1
    )
) else (
    echo [1/2] Entorno virtual .venv existente.
)

echo [2/2] Instalando dependencias ...
".venv\Scripts\python.exe" -m pip install --upgrade pip >nul
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Fallo la instalacion de dependencias.
    exit /b 1
)

echo.
echo Entorno listo. Usa scripts\start_app.bat o scripts\run_tests.bat
endlocal
