#!/usr/bin/env python
"""Script para mostrar dónde están las grabaciones y su información."""
import os
from pathlib import Path
from backend.config import RECORDINGS_DIR, DATA_DIR
from automation.storage import list_recordings, load_recording

print("=" * 60)
print("INFORMACIÓN DE GRABACIONES")
print("=" * 60)
print()

# Mostrar ruta completa
print(f"📁 Ruta de grabaciones:")
print(f"   {RECORDINGS_DIR.resolve()}")
print()

# Verificar si existe
if RECORDINGS_DIR.exists():
    print(f"✅ La carpeta existe")
else:
    print(f"❌ La carpeta NO existe")
print()

# Listar archivos JSON
json_files = list(RECORDINGS_DIR.glob("*.json"))
print(f"📄 Archivos JSON encontrados: {len(json_files)}")
for json_file in json_files:
    size = json_file.stat().st_size
    mod_time = os.path.getmtime(json_file)
    from datetime import datetime
    mod_date = datetime.fromtimestamp(mod_time).strftime("%Y-%m-%d %H:%M:%S")
    print(f"   - {json_file.name} ({size} bytes, modificado: {mod_date})")
print()

# Listar grabaciones reconocidas por el sistema
recordings = list_recordings()
print(f"🎬 Grabaciones reconocidas por el sistema: {len(recordings)}")
for name in recordings:
    recording = load_recording(name)
    if recording:
        action_count = len(recording.actions)
        from datetime import datetime
        created_date = datetime.fromtimestamp(recording.created_at).strftime("%Y-%m-%d %H:%M:%S")
        print(f"   - {name}")
        print(f"     • {action_count} acciones")
        print(f"     • Creada: {created_date}")
print()

# Información adicional
print("💡 Información adicional:")
print(f"   • Directorio de datos: {DATA_DIR.resolve()}")
print(f"   • Las grabaciones también se pueden ver en la interfaz web")
print(f"     en http://127.0.0.1:8000")
print()

print("=" * 60)

