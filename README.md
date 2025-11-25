## Automatizador de historiales clínicos (Windows 11)

Aplicación local pensada para grabar clics en Windows 11, reutilizarlos con datos del Excel `Historias_Clinicas_a_descargar.xlsx` y descargar informes de forma masiva.

### Arquitectura

- **Backend FastAPI** (`backend/main.py`): expone endpoints REST para grabar, reproducir y lanzar bucles con datos del Excel.
- **Módulos de automatización** (`automation/*`):
  - `recorder.py`: usa `pynput` para capturar movimientos/clics/teclas a nivel del sistema.
  - `player.py`: ejecuta los pasos con `pyautogui` y permite sustituir marcadores como `{NHC}` antes de cada iteración.
  - `excel.py`: lee el fichero `Historias_Clinicas_a_descargar.xlsx` (columna `NHC`) mediante `pandas`.
  - `storage.py` + `models.py`: serializan las grabaciones en JSON dentro de `data/recordings`.
- **Frontend estático** (`frontend/`): panel web (servido por FastAPI) para iniciar/detener grabaciones, cargar Excel y lanzar el bucle. Incluye botón de ayuda con instrucciones rápidas.

### Requisitos

```
Python 3.11+
pip install -r requirements.txt
```

En Windows 11 también debes conceder permiso a la app para “controlar el dispositivo de entrada” la primera vez (Configuración → Privacidad y seguridad → Interacción con el dispositivo de entrada).

### Uso rápido

1. Ejecuta `python backend/main.py`.
2. Se abrirá `http://127.0.0.1:8000` con el panel.
3. Pulsa **Iniciar grabación**, realiza la secuencia (copiar NHC, navegar, descargar PDF) y **Detén grabación**.
4. Sube `Historias_Clinicas_a_descargar.xlsx`. La app detecta la columna `NHC` y te deja probar una sola iteración o lanzar el bucle completo.
5. El backend sustituye `{NHC}` en los pasos antes de ejecutar cada fila y confirma la descarga del PDF replicando tus clics.

### Empaquetado portable

Hay un script listo para Windows (`build_exe.bat`) que automatiza la creación del `.exe`:

1. Abre PowerShell en la carpeta del proyecto.
2. Ejecuta `.\build_exe.bat`.
3. El script crea (si hace falta) un entorno virtual, instala dependencias y lanza PyInstaller con los assets necesarios (`frontend`).
4. El ejecutable final se copia a `dist/AutoHistorias_portable/AutoHistorias.exe` junto con el README y `requirements.txt`.

**Notas**:
- Al correr el `.exe`, las grabaciones y logs se guardan en `%APPDATA%\AutoHistorias\recordings` y `%APPDATA%\AutoHistorias\logs`.
- Sube tu Excel `Historias_Clinicas_a_descargar.xlsx` desde la interfaz y el backend lo almacenará también en `%APPDATA%\AutoHistorias`.
- Si PyInstaller no está en el PATH, el script ya lo instala dentro del entorno virtual.

### Ayuda y soporte

- Botón **Ayuda** en la UI: abre un modal con los pasos anteriores y consejos de estabilidad (fijar resolución, usar accesos rápidos).
- Logs: cada ejecución guarda un registro en `%APPDATA%\AutoHistorias\logs\automation.log` (en desarrollo, `data/logs/automation.log`).
- Configuración: variables clave (tiempos de espera, atajos) están en `backend/config.py`.

Para dudas o ampliaciones (por ejemplo, usar reconocimiento visual, añadir validaciones o scheduling), actualiza este README o abre un issue en tu control de versiones.

### Ejemplo completo (Windows 11)

1. Clona o descarga esta carpeta y descomprimirla en `C:\AutoHistorias`.
2. En PowerShell: `cd C:\AutoHistorias` y ejecuta `.\build_exe.bat`.
3. Abre `dist\AutoHistorias_portable\AutoHistorias.exe`. Windows pedirá permiso para controlar teclado/ratón; concédelo.
4. Desde el panel web:
   - Pulsa **Iniciar grabación**, realiza la secuencia y detén.
   - Sube tu archivo `Historias_Clinicas_a_descargar.xlsx` con la columna `NHC`.
   - Selecciona la grabación y pulsa **Lanzar bucle**.
5. Los PDFs descargados quedarán en la carpeta de descargas que uses durante la grabación; las grabaciones quedan disponibles para reutilizarse en `%APPDATA%\AutoHistorias\recordings`.
