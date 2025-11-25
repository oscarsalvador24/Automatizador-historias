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

Para generar un `.exe` sin instalación:

```
pip install pyinstaller
pyinstaller backend/main.py --onefile --name AutoHistorias
```

El ejecutable resultante usa los recursos embebidos (frontend estático, plantillas y scripts) y puede distribuirse tal cual sin instalador. Si prefieres AppInstaller/MSIX o integración con Tauri/Electron, la lógica Python permanece igual; solo cambia el contenedor.

### Ayuda y soporte

- Botón **Ayuda** en la UI: abre un modal con los pasos anteriores y consejos de estabilidad (fijar resolución, usar accesos rápidos).
- Logs: cada ejecución guarda un registro en `data/logs/automation.log`.
- Configuración: variables clave (tiempos de espera, atajos) están en `backend/config.py`.

Para dudas o ampliaciones (por ejemplo, usar reconocimiento visual, añadir validaciones o scheduling), actualiza este README o abre un issue en tu control de versiones.
