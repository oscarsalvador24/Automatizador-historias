from __future__ import annotations

import shutil
from typing import Optional

from fastapi import BackgroundTasks, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from loguru import logger
from pydantic import BaseModel

from backend import config
from automation.excel import ExcelFormatError, read_nhc_values
from automation.player import ActionPlayer
from automation.recorder import ActionRecorder
from automation.storage import (
    list_recordings, 
    load_recording, 
    save_recording, 
    delete_action_from_recording,
    delete_actions_by_indices,
    insert_delay,
    insert_action_at_index
)
from automation.hotkeys import hotkey_manager


app = FastAPI(title="Auto Historias Clínicas", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

logger.add(config.LOGS_DIR / "automation.log", rotation="1 MB", retention=5)

recorder = ActionRecorder()
player = ActionPlayer()


# Configurar callbacks de atajos de teclado
def _hotkey_start_recording():
    """Callback para iniciar grabación con Control+G."""
    try:
        if not recorder.is_running:
            recording = recorder.start(name=config.DEFAULT_RECORDING_NAME)
            logger.info("🎙️  Grabación iniciada con atajo: {}", recording.name)
    except Exception as e:
        logger.error(f"Error iniciando grabación con atajo: {e}")


def _hotkey_wait_next_action():
    """Callback para activar modo espera de siguiente acción (Ctrl+Alt+I)."""
    import threading
    def wait_in_thread():
        try:
            if recorder.is_running:
                success = recorder.wait_for_next_action(timeout=10.0)
                if not success:
                    logger.warning("No se capturó ninguna acción en el tiempo límite")
            else:
                logger.warning("Ctrl+Alt+I presionado pero no hay grabación activa")
        except Exception as e:
            logger.error(f"Error esperando acción: {e}")
    
    # Ejecutar en thread separado porque wait_for_next_action bloquea
    thread = threading.Thread(target=wait_in_thread, daemon=True)
    thread.start()


def _hotkey_capture_mouse_position():
    """Callback para capturar posición del ratón (Ctrl+Alt+M)."""
    try:
        if recorder.is_running:
            success = recorder.capture_mouse_position()
            if success:
                logger.info("📍 Posición del ratón guardada")
            else:
                logger.warning("No se pudo guardar la posición")
        else:
            logger.warning("Ctrl+Alt+M presionado pero no hay grabación activa")
    except Exception as e:
        logger.error(f"Error capturando posición: {e}")


def _hotkey_stop_recording():
    """Callback para detener grabación con Control+F."""
    try:
        if recorder.is_running:
            recording = recorder.stop()
            path = save_recording(recording)
            logger.info("💾 Grabación detenida con atajo y guardada en: {}", path)
    except Exception as e:
        logger.error(f"Error deteniendo grabación con atajo: {e}")


def _hotkey_stop_playback():
    """Callback para detener reproducción con Control+Shift+F."""
    try:
        if player.is_playing:
            player.stop()
            logger.info("⏹️  Reproducción detenida con atajo")
    except Exception as e:
        logger.error(f"Error deteniendo reproducción con atajo: {e}")


def _hotkey_start_automation():
    """Callback para iniciar el bucle automáticamente con Ctrl+Alt+B."""
    import threading
    from pathlib import Path
    
    def start_in_thread():
        try:
            if player.is_playing:
                logger.warning("Ya hay una reproducción en curso")
                return
            
            # Obtener la última grabación o la grabación por defecto
            recordings = list_recordings()
            if not recordings:
                logger.error("No hay grabaciones disponibles. Graba primero una secuencia.")
                return
            
            # Usar la última grabación (más reciente) o la grabación por defecto
            if config.DEFAULT_RECORDING_NAME in recordings:
                recording_name = config.DEFAULT_RECORDING_NAME
            else:
                # Ordenar por fecha de modificación y tomar la más reciente
                recording_files = [
                    (r, (config.RECORDINGS_DIR / f"{r}.json").stat().st_mtime) 
                    for r in recordings
                ]
                recording_name = max(recording_files, key=lambda x: x[1])[0]
                logger.info("Usando grabación más reciente: {}", recording_name)
            
            recording = load_recording(recording_name)
            if not recording:
                logger.error("No se pudo cargar la grabación: {}", recording_name)
                return
            
            # Verificar que el Excel esté cargado
            excel_path = config.DATA_DIR / config.EXCEL_FILENAME
            if not excel_path.exists():
                logger.error("❌ El Excel no está cargado. Por favor, súbelo desde la interfaz web.")
                return
            
            # Leer valores del Excel
            try:
                nhc_values = read_nhc_values(excel_path)
            except (ExcelFormatError, FileNotFoundError) as exc:
                logger.error("Error leyendo Excel: {}", exc)
                return
            
            if not nhc_values:
                logger.error("El Excel no contiene valores NHC")
                return
            
            logger.info("🚀 Iniciando bucle automático con hotkey:")
            logger.info("   - Grabación: {}", recording_name)
            logger.info("   - Total NHC: {}", len(nhc_values))
            
            # Iniciar el bucle directamente (ya estamos en un thread separado)
            run_batch(recording_name, nhc_values)
            
        except Exception as e:
            logger.error("Error iniciando automatización con hotkey: {}", e)
    
    # Ejecutar en thread separado
    thread = threading.Thread(target=start_in_thread, daemon=True)
    thread.start()


# Registrar callbacks
hotkey_manager.register_callback('start_recording', _hotkey_start_recording)
hotkey_manager.register_callback('wait_next_action', _hotkey_wait_next_action)
hotkey_manager.register_callback('capture_mouse_position', _hotkey_capture_mouse_position)
hotkey_manager.register_callback('stop_recording', _hotkey_stop_recording)
hotkey_manager.register_callback('stop_playback', _hotkey_stop_playback)
hotkey_manager.register_callback('start_automation', _hotkey_start_automation)


# Eventos de inicio/cierre de la aplicación
@app.on_event("startup")
async def startup_event():
    """Inicia el listener de atajos globales al arrancar la app."""
    hotkey_manager.start()
    logger.info("✨ Atajos de teclado habilitados:")
    logger.info("   Ctrl+G / Ctrl+R     → Iniciar grabación")
    logger.info("   Ctrl+Alt+I          → Grabar siguiente acción (click/tecla)")
    logger.info("   Ctrl+Alt+M          → Grabar posición del ratón")
    logger.info("   Ctrl+F              → Detener grabación")
    logger.info("   Ctrl+Alt+B          → Iniciar bucle automático (Begin)")
    logger.info("   Ctrl+Shift+F        → Detener reproducción del bucle")


@app.on_event("shutdown")
async def shutdown_event():
    """Detiene el listener de atajos globales al cerrar la app."""
    hotkey_manager.stop()
    logger.info("Atajos de teclado deshabilitados")


FRONTEND_DIR = config.BASE_DIR / "frontend"
INDEX_HTML = FRONTEND_DIR / "index.html"
app.mount("/assets", StaticFiles(directory=FRONTEND_DIR), name="assets")


class StartRecordingRequest(BaseModel):
    name: Optional[str] = None


class PlaybackRequest(BaseModel):
    recording_name: str
    limit: Optional[int] = None


class DeleteActionsRequest(BaseModel):
    recording_name: str
    indices: list[int]


class InsertDelayRequest(BaseModel):
    recording_name: str
    index: int
    seconds: float


class InsertActionRequest(BaseModel):
    recording_name: str
    index: int
    action_type: str
    payload: dict


@app.get("/", response_class=HTMLResponse)
def root():
    if INDEX_HTML.exists():
        return INDEX_HTML.read_text(encoding="utf-8")
    return "<h1>Auto Historias Clínicas</h1><p>Interfaz no encontrada.</p>"


@app.get("/api/status")
def status():
    excel_path = config.DATA_DIR / config.EXCEL_FILENAME
    excel_loaded = excel_path.exists()
    return {
        "recording_active": recorder.is_running,
        "playback_active": player.is_playing,
        "available_recordings": list_recordings(),
        "excel_loaded": excel_loaded,
        "excel_path": str(excel_path) if excel_loaded else None,
    }


@app.post("/api/recordings/start")
def start_recording(payload: StartRecordingRequest):
    name = payload.name or config.DEFAULT_RECORDING_NAME
    try:
        recording = recorder.start(name=name)
        return {"message": f"Grabación '{recording.name}' en curso."}
    except RuntimeError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/recordings/stop")
def stop_recording():
    if not recorder.is_running:
        raise HTTPException(status_code=400, detail="No hay grabación activa.")
    recording = recorder.stop()
    path = save_recording(recording)
    return {"message": f"Grabación guardada en {path.name}", "recording": serialize_recording(recording)}


@app.post("/api/excel/upload")
def upload_excel(file: UploadFile = File(...)):
    destination = config.DATA_DIR / config.EXCEL_FILENAME
    with destination.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    try:
        values = read_nhc_values(destination)
    except (ExcelFormatError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return {"message": f"Excel cargado ({len(values)} valores)", "items": len(values)}


@app.post("/api/automation/run")
def run_automation(request: PlaybackRequest, background_tasks: BackgroundTasks):
    if player.is_playing:
        raise HTTPException(status_code=400, detail="Ya hay una reproducción en curso.")
    
    recording = load_recording(request.recording_name)
    if not recording:
        raise HTTPException(status_code=404, detail="Grabación no encontrada.")

    excel_path = config.DATA_DIR / config.EXCEL_FILENAME
    try:
        nhc_values = read_nhc_values(excel_path)
    except (ExcelFormatError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    if request.limit:
        nhc_values = nhc_values[: request.limit]

    background_tasks.add_task(run_batch, recording.name, nhc_values)
    return {"message": f"Automatización lanzada para {len(nhc_values)} NHC."}


@app.post("/api/automation/stop")
def stop_automation():
    """Detiene la reproducción actual."""
    if not player.is_playing:
        raise HTTPException(status_code=400, detail="No hay reproducción activa.")
    player.stop()
    return {"message": "Reproducción detenida."}


@app.get("/api/recordings/{recording_name}")
def get_recording_details(recording_name: str):
    """Obtiene los detalles de una grabación específica."""
    recording = load_recording(recording_name)
    if not recording:
        raise HTTPException(status_code=404, detail="Grabación no encontrada.")
    return serialize_recording(recording)


@app.delete("/api/recordings/{recording_name}/actions/{action_id}")
def delete_action(recording_name: str, action_id: str):
    """Elimina una acción específica de una grabación."""
    success = delete_action_from_recording(recording_name, action_id)
    if not success:
        raise HTTPException(status_code=404, detail="Grabación o acción no encontrada.")
    return {"message": "Acción eliminada correctamente."}


@app.post("/api/recordings/{recording_name}/delete-actions")
def delete_multiple_actions(recording_name: str, request: DeleteActionsRequest):
    """Elimina múltiples acciones de una grabación por sus índices."""
    success = delete_actions_by_indices(request.recording_name, request.indices)
    if not success:
        raise HTTPException(status_code=404, detail="Grabación no encontrada.")
    return {"message": f"{len(request.indices)} acciones eliminadas."}


@app.post("/api/recordings/{recording_name}/insert-delay")
def insert_delay_action(recording_name: str, request: InsertDelayRequest):
    """Inserta un delay (espera) en una posición específica de la grabación."""
    if request.seconds < 0:
        raise HTTPException(status_code=400, detail="Los segundos deben ser >= 0")
    
    success = insert_delay(request.recording_name, request.index, request.seconds)
    if not success:
        raise HTTPException(status_code=404, detail="Grabación no encontrada o índice inválido.")
    
    recording = load_recording(recording_name)
    return {
        "message": f"Delay de {request.seconds}s insertado en posición {request.index}.",
        "recording": serialize_recording(recording)
    }


@app.post("/api/recordings/{recording_name}/insert-action")
def insert_action(recording_name: str, request: InsertActionRequest):
    """Inserta una acción en una posición específica de la grabación."""
    action_data = {
        "type": request.action_type,
        "payload": request.payload
    }
    
    success = insert_action_at_index(request.recording_name, request.index, action_data)
    if not success:
        raise HTTPException(status_code=404, detail="Grabación no encontrada, índice inválido o tipo de acción incorrecto.")
    
    recording = load_recording(recording_name)
    return {
        "message": f"Acción insertada en posición {request.index}.",
        "recording": serialize_recording(recording)
    }


def run_batch(recording_name: str, nhc_values: list[str]) -> None:
    import pyperclip
    
    recording = load_recording(recording_name)
    if not recording:
        logger.error("Grabación '{}' no disponible en ejecución diferida", recording_name)
        return

    for idx, nhc in enumerate(nhc_values, start=1):
        if not player.is_playing and idx > 1:
            # Si el usuario detuvo la reproducción, salir
            logger.warning("Reproducción detenida por el usuario en iteración {}", idx)
            break
        logger.info("Iteración {} / {} → NHC {}", idx, len(nhc_values), nhc)
        
        # Copiar el NHC al portapapeles antes de cada iteración
        pyperclip.copy(nhc)
        logger.debug("NHC '{}' copiado al portapapeles", nhc)
        
        replacements = {config.PLACEHOLDER_PATTERN: nhc}
        player.play(recording, replacements)


def serialize_recording(recording):
    return {
        "name": recording.name,
        "created_at": recording.created_at,
        "actions": [
            {
                "id": action.id,
                "type": action.type, 
                "payload": action.payload, 
                "timestamp": action.timestamp
            } 
            for action in recording.actions
        ],
        "total_actions": len(recording.actions),
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=True)
