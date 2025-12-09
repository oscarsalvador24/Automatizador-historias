@echo off
setlocal EnableExtensions

REM Script de apoyo para generar AutoHistorias.exe en Windows 11
IF NOT EXIST .venv (
    py -3.11 -m venv .venv
)

call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install pyinstaller

REM Usar el script run_app.py (debe existir en el directorio)
IF NOT EXIST run_app.py (
    echo ERROR: run_app.py no encontrado. Asegurate de que existe en el directorio raiz.
    exit /b 1
)

REM Compilar con PyInstaller incluyendo todas las dependencias necesarias
pyinstaller run_app.py ^
    --name AutoHistorias ^
    --onefile ^
    --console ^
    --add-data "frontend;frontend" ^
    --hidden-import=pynput.keyboard ^
    --hidden-import=pynput.mouse ^
    --hidden-import=pynput.keyboard._win32 ^
    --hidden-import=pynput.mouse._win32 ^
    --hidden-import=pyautogui ^
    --hidden-import=pywinauto ^
    --hidden-import=fastapi ^
    --hidden-import=uvicorn ^
    --hidden-import=uvicorn.lifespan ^
    --hidden-import=uvicorn.lifespan.on ^
    --hidden-import=uvicorn.protocols ^
    --hidden-import=uvicorn.protocols.http ^
    --hidden-import=uvicorn.protocols.http.auto ^
    --hidden-import=uvicorn.protocols.websockets ^
    --hidden-import=uvicorn.protocols.websockets.auto ^
    --hidden-import=uvicorn.loops ^
    --hidden-import=uvicorn.loops.auto ^
    --hidden-import=uvicorn.loops.auto.auto ^
    --collect-all pynput ^
    --collect-all pyautogui ^
    --collect-all pywinauto

IF ERRORLEVEL 1 (
    echo.
    echo Fallo en PyInstaller. Revisa los logs anteriores.
    exit /b 1
)

IF NOT EXIST dist\AutoHistorias_portable (
    mkdir dist\AutoHistorias_portable
)

copy /Y dist\AutoHistorias.exe dist\AutoHistorias_portable\AutoHistorias.exe >NUL
copy /Y README.md dist\AutoHistorias_portable\README.md >NUL
copy /Y requirements.txt dist\AutoHistorias_portable\requirements.txt >NUL

echo.
echo ========================================
echo Build completado exitosamente!
echo ========================================
echo.
echo Ejecutable: dist\AutoHistorias_portable\AutoHistorias.exe
echo.
echo NOTAS IMPORTANTES:
echo - El .exe puede tardar unos segundos en iniciar (PyInstaller lo desempaqueta)
echo - Windows puede mostrar advertencia de seguridad la primera vez
echo - Asegurate de conceder permisos para "controlar dispositivo de entrada"
echo - Los logs y grabaciones se guardan en %%APPDATA%%\AutoHistorias\
echo.
endlocal
