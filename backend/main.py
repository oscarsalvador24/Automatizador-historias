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
from automation.storage import list_recordings, load_recording, save_recording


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

FRONTEND_DIR = config.BASE_DIR / "frontend"
INDEX_HTML = FRONTEND_DIR / "index.html"
app.mount("/assets", StaticFiles(directory=FRONTEND_DIR), name="assets")


class StartRecordingRequest(BaseModel):
    name: Optional[str] = None


class PlaybackRequest(BaseModel):
    recording_name: str
    limit: Optional[int] = None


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


def run_batch(recording_name: str, nhc_values: list[str]) -> None:
    recording = load_recording(recording_name)
    if not recording:
        logger.error("Grabación '{}' no disponible en ejecución diferida", recording_name)
        return

    for idx, nhc in enumerate(nhc_values, start=1):
        logger.info("Iteración {} / {} → NHC {}", idx, len(nhc_values), nhc)
        replacements = {config.PLACEHOLDER_PATTERN: nhc}
        player.play(recording, replacements)


def serialize_recording(recording):
    return {
        "name": recording.name,
        "created_at": recording.created_at,
        "actions": [{"type": action.type, "payload": action.payload, "timestamp": action.timestamp} for action in recording.actions],
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=True)
