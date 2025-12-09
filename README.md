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

1. Ejecuta `python -m backend.main`.
2. Se abrirá `http://127.0.0.1:8000` con el panel.
3. Pulsa **Iniciar grabación** (o `Ctrl+G`).
4. **Mueve el ratón a cada posición importante y presiona `Ctrl+I` para marcarla.** Repite para todas las posiciones donde necesites hacer click.
5. Si necesitas escribir texto o usar teclas especiales, el sistema los grabará automáticamente.
6. Pulsa **Detener y guardar** (o `Ctrl+F`).
7. En la sección **Editar grabación**, carga tu grabación y elimina las acciones innecesarias si las hay.
8. Sube `Historias_Clinicas_a_descargar.xlsx`. La app detecta la columna `NHC` y te deja probar una sola iteración o lanzar el bucle completo.
9. Selecciona la grabación y pulsa **Lanzar bucle**. El backend repetirá los pasos con movimiento instantáneo del ratón.
10. Si necesitas detener el bucle, usa `Ctrl+Shift+F` o el botón **Detener bucle**.

### Atajos de teclado globales

La aplicación incluye atajos de teclado que funcionan incluso cuando la ventana no está en primer plano:

- **`Ctrl + G`**: Iniciar grabación
- **`Ctrl + I`**: **Marcar posición del ratón** (captura posición actual como click)
- **`Ctrl + F`**: Detener y guardar grabación
- **`Ctrl + Shift + F`**: Detener bucle de reproducción en curso

Estos atajos te permiten controlar la grabación sin necesidad de volver al navegador.

### Método de grabación mejorado

**Nuevo sistema de grabación preciso:**
- Ya **no se graban movimientos continuos** del ratón (evita ruido y grabaciones innecesarias)
- Mueve el ratón a cada posición importante y presiona **`Ctrl+I`** para marcarla
- Cada posición marcada con `Ctrl+I` será un click en la reproducción
- El movimiento entre posiciones es **instantáneo** durante la reproducción
- Esto hace las grabaciones más rápidas, precisas y fáciles de editar

**Ejemplo de uso:**
1. Presiona `Ctrl+G` para iniciar
2. Mueve el ratón al primer botón → Presiona `Ctrl+I`
3. Mueve el ratón al segundo campo → Presiona `Ctrl+I`
4. Escribe texto o usa teclas (se graban automáticamente)
5. Mueve el ratón al botón final → Presiona `Ctrl+I`
6. Presiona `Ctrl+F` para guardar

### Empaquetado portable

Hay un script listo para Windows (`build_exe.bat`) que automatiza la creación del `.exe`:

1. Abre PowerShell en la carpeta del proyecto.
2. Ejecuta `.\build_exe.bat`.
3. El script crea (si hace falta) un entorno virtual, instala dependencias y lanza PyInstaller con los assets necesarios (`frontend`).
4. El ejecutable final se copia a `dist/AutoHistorias_portable/AutoHistorias.exe` junto con el README y `requirements.txt`.

**Notas**:
- Al correr el `.exe`, las grabaciones y logs se guardan en `%APPDATA%\AutoHistorias\recordings` y `%APPDATA%\AutoHistorias\logs`.
- Sube tu Excel `Historias_Clinicas_a_descargar.xlsx` desde la interfaz y el backend lo almacenará también en `%APPDATA%\AutoHistorias`.
- El script incluye todas las dependencias necesarias (pynput, pyautogui, uvicorn, etc.).
- El .exe puede tardar 2-5 segundos en iniciar (normal con PyInstaller --onefile).
- **Hotkeys globales**: Los atajos `Ctrl+G`, `Ctrl+I`, `Ctrl+F` deberían funcionar en el .exe. Si no funcionan, usa la interfaz web como alternativa.
- **Permisos Windows 11**: Asegúrate de conceder permisos para "controlar dispositivo de entrada" (Configuración → Privacidad y seguridad).

Para más detalles sobre posibles problemas de compilación, consulta `NOTAS_COMPILACION.md`.

### Atajos de teclado globales

La aplicación incluye atajos de teclado que funcionan **globalmente** (incluso cuando no estés en la ventana del navegador):

- **`Ctrl+G`**: Iniciar grabación
- **`Ctrl+F`**: Detener y guardar grabación
- **`Ctrl+Shift+F`**: Detener el bucle de reproducción (crucial para cancelar ejecuciones largas)

Estos atajos te permiten controlar la aplicación sin tener que volver al navegador.

### Ayuda y soporte

- Botón **Ayuda** en la UI: abre un modal con los pasos anteriores y consejos de estabilidad (fijar resolución, usar accesos rápidos).
- **Editor de grabaciones**: puedes revisar todas las acciones grabadas y eliminar las innecesarias (como minimizar el navegador) desde la interfaz web.
- **Velocidad optimizada**: el movimiento del ratón es instantáneo (0.0s) ya que siempre se mueve a los mismos píxeles.
- Logs: cada ejecución guarda un registro en `%APPDATA%\AutoHistorias\logs\automation.log` (en desarrollo, `data/logs/automation.log`).
- Configuración: variables clave (tiempos de espera, velocidad) están en `backend/config.py`.

Para dudas o ampliaciones (por ejemplo, usar reconocimiento visual, añadir validaciones o scheduling), actualiza este README o abre un issue en tu control de versiones.

### Mejoras de velocidad y edición

- **Movimiento instantáneo del ratón**: Los movimientos del ratón se ejecutan instantáneamente (sin animación) para mayor velocidad, ya que siempre se dirigen a los mismos píxeles.
- **Editor de acciones**: Puedes revisar todas las acciones grabadas y eliminar las innecesarias (como minimizar ventanas) antes de ejecutar el bucle.
- **Control total del bucle**: Detén la ejecución en cualquier momento con `Ctrl+Shift+F` sin necesidad de cerrar la aplicación.

### Ejemplo completo (Windows 11)

1. Clona o descarga esta carpeta y descomprimirla en `C:\AutoHistorias`.
2. En PowerShell: `cd C:\AutoHistorias` y ejecuta `.\build_exe.bat`.
3. Abre `dist\AutoHistorias_portable\AutoHistorias.exe`. Windows pedirá permiso para controlar teclado/ratón; concédelo.
4. Desde el panel web:
   - Pulsa **Iniciar grabación** (o `Ctrl+G`), realiza la secuencia y detén con `Ctrl+F`.
   - Ve a **Editar grabación**, carga tu grabación y elimina acciones innecesarias.
   - Sube tu archivo `Historias_Clinicas_a_descargar.xlsx` con la columna `NHC`.
   - Selecciona la grabación y pulsa **Lanzar bucle**.
   - Si necesitas detenerlo, usa `Ctrl+Shift+F`.
5. Los PDFs descargados quedarán en la carpeta de descargas que uses durante la grabación; las grabaciones quedan disponibles para reutilizarse en `%APPDATA%\AutoHistorias\recordings`.
