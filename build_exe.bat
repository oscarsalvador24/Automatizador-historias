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

pyinstaller backend\main.py ^
    --name AutoHistorias ^
    --onefile ^
    --add-data "frontend;frontend"

IF ERRORLEVEL 1 (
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
echo Build completado. Ejecutable listo en dist\AutoHistorias_portable\AutoHistorias.exe
endlocal
