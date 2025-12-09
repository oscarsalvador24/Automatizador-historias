@echo off
REM Script para verificar que todo está listo para compilar
echo Verificando que todo está listo para la compilación...
echo.

echo [1/5] Verificando Python...
python --version
IF ERRORLEVEL 1 (
    echo ERROR: Python no encontrado
    exit /b 1
)
echo OK
echo.

echo [2/5] Verificando archivo run_app.py...
IF NOT EXIST run_app.py (
    echo ERROR: run_app.py no encontrado
    exit /b 1
)
python -c "import run_app" 2>NUL
IF ERRORLEVEL 1 (
    echo ERROR: run_app.py no es válido
    exit /b 1
)
echo OK
echo.

echo [3/5] Verificando módulos del proyecto...
python -c "import backend.main; import automation.hotkeys; import automation.recorder" 2>NUL
IF ERRORLEVEL 1 (
    echo ERROR: Algunos módulos no pueden importarse
    exit /b 1
)
echo OK
echo.

echo [4/5] Verificando carpeta frontend...
IF NOT EXIST frontend (
    echo ERROR: Carpeta frontend no encontrada
    exit /b 1
)
IF NOT EXIST frontend\index.html (
    echo ERROR: frontend\index.html no encontrado
    exit /b 1
)
echo OK
echo.

echo [5/5] Verificando dependencias...
python -c "import pynput, pyautogui, fastapi, uvicorn, pandas" 2>NUL
IF ERRORLEVEL 1 (
    echo ADVERTENCIA: Algunas dependencias pueden no estar instaladas
    echo El script build_exe.bat las instalará automáticamente
) ELSE (
    echo OK
)
echo.

echo ========================================
echo Verificación completada!
echo ========================================
echo.
echo Todo está listo para compilar.
echo Ejecuta: .\build_exe.bat
echo.

