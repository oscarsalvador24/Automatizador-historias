# Notas sobre Compilación a .exe

## Potenciales Problemas y Soluciones

### ✅ Problemas Resueltos en el Script Actualizado

#### 1. **Punto de Entrada Correcto**
- **Problema**: `pyinstaller backend\main.py` no funciona porque `backend` no es un módulo ejecutable directo
- **Solución**: Creamos `run_app.py` temporal que importa y ejecuta `backend.main:app`

#### 2. **Dependencias Ocultas de pynput**
- **Problema**: PyInstaller no detecta automáticamente los módulos internos de `pynput` (`_win32`)
- **Solución**: 
  - `--hidden-import=pynput.keyboard._win32`
  - `--hidden-import=pynput.mouse._win32`
  - `--collect-all pynput` (incluye todas las sub-dependencias)

#### 3. **Dependencias de pyautogui**
- **Problema**: `pyautogui` tiene dependencias opcionales que pueden faltar
- **Solución**: `--collect-all pyautogui` para incluir todo

#### 4. **Módulos de uvicorn**
- **Problema**: FastAPI/uvicorn usan imports dinámicos que PyInstaller no detecta
- **Solución**: Múltiples `--hidden-import` para módulos críticos de uvicorn

### ⚠️ Problemas Conocidos y Soluciones

#### 1. **Hotkeys Globales en .exe**
**Problema**: Los hotkeys globales con `pynput` pueden tener problemas en algunos sistemas.

**Solución**:
- El código ya está preparado para manejar excepciones
- Si los hotkeys no funcionan, la app sigue funcionando desde la interfaz web
- **Prueba primero**: Ejecuta el .exe y verifica si `Ctrl+G`, `Ctrl+I`, etc. funcionan

**Si no funcionan los hotkeys**:
- Usa la interfaz web (botones) como alternativa
- O modifica el código para usar `keyboard` library en vez de `pynput` (requiere más configuración)

#### 2. **Tiempo de Inicio Lento**
**Problema**: PyInstaller con `--onefile` desempaqueta todo a un directorio temporal al iniciar.

**Solución**:
- Es normal, puede tardar 2-5 segundos la primera vez
- Considera usar `--onedir` en vez de `--onefile` para iniciar más rápido (pero distribuye una carpeta completa)

#### 3. **Antivirus/Windows Defender**
**Problema**: Los .exe creados con PyInstaller suelen activar falsos positivos.

**Solución**:
- Añade una excepción en Windows Defender para el ejecutable
- Firma el .exe con un certificado (opcional, requiere certificado)

#### 4. **Permisos de Windows 11**
**Problema**: Windows 11 requiere permisos explícitos para controlar teclado/ratón.

**Solución**:
- El usuario debe conceder permisos manualmente la primera vez
- Configuración → Privacidad y seguridad → Interacción con el dispositivo de entrada

#### 5. **Dependencias de pywinauto**
**Problema**: `pywinauto` puede necesitar DLLs adicionales.

**Solución**:
- El script incluye `--collect-all pywinauto`
- Si falta algo, prueba con `--hidden-import=comtypes`

### 🔧 Alternativas de Compilación

#### Opción 1: Modo --onedir (más rápido)
```batch
pyinstaller run_app.py --name AutoHistorias --onedir ...
```
- **Ventaja**: Inicio más rápido
- **Desventaja**: Distribuyes una carpeta completa (no un solo .exe)

#### Opción 2: Crear archivo .spec
Para más control, puedes crear `AutoHistorias.spec`:
```python
# AutoHistorias.spec
a = Analysis(
    ['run_app.py'],
    pathex=[],
    binaries=[],
    datas=[('frontend', 'frontend')],
    hiddenimports=[
        'pynput.keyboard', 'pynput.mouse',
        'pynput.keyboard._win32', 'pynput.mouse._win32',
        'pyautogui', 'pywinauto',
        # ... más imports
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
)
```

Luego compilar con: `pyinstaller AutoHistorias.spec`

### 🧪 Cómo Probar el .exe

1. **Compilar**: `.\build_exe.bat`
2. **Ejecutar**: `dist\AutoHistorias_portable\AutoHistorias.exe`
3. **Verificar**:
   - ✅ Se abre el navegador automáticamente en `http://127.0.0.1:8000`
   - ✅ Los hotkeys funcionan: `Ctrl+G`, `Ctrl+I`, `Ctrl+F`, `Ctrl+Shift+F`
   - ✅ La grabación funciona
   - ✅ La reproducción funciona
   - ✅ Los logs se crean en `%APPDATA%\AutoHistorias\logs\`

### 🐛 Si Algo Falla

#### Ver Logs Detallados:
```batch
pyinstaller --log-level=DEBUG run_app.py ...
```

#### Probar sin --onefile primero:
```batch
pyinstaller --onedir --console run_app.py ...
```
Y ejecutar desde `dist\run_app\run_app.exe` para ver errores más claros.

#### Verificar Dependencias Faltantes:
Usa `pyinstxtractor` o revisa los logs de PyInstaller para ver qué módulos faltan.

### 📋 Checklist Pre-Compilación

- [ ] Todas las dependencias instaladas (`pip install -r requirements.txt`)
- [ ] El código funciona en desarrollo (`python -m backend.main`)
- [ ] Los hotkeys funcionan en desarrollo
- [ ] Las grabaciones se guardan correctamente
- [ ] La interfaz web carga correctamente

### 📋 Checklist Post-Compilación

- [ ] El .exe inicia sin errores
- [ ] El navegador se abre automáticamente
- [ ] Los hotkeys funcionan (`Ctrl+G`, `Ctrl+I`, etc.)
- [ ] Puedes iniciar/detener grabaciones
- [ ] Puedes marcar posiciones con `Ctrl+I`
- [ ] Puedes cargar Excel
- [ ] Puedes ejecutar bucles
- [ ] Los logs se crean en `%APPDATA%\AutoHistorias\`
- [ ] Las grabaciones se guardan en `%APPDATA%\AutoHistorias\recordings\`

### 🔗 Referencias

- [PyInstaller Documentation](https://pyinstaller.org/)
- [pynput GitHub Issues](https://github.com/moses-palmer/pynput/issues)
- [pyautogui with PyInstaller](https://pyautogui.readthedocs.io/en/latest/install.html)

