from __future__ import annotations

import json
from pathlib import Path
from typing import List, Optional

from loguru import logger
from backend.config import RECORDINGS_DIR
from .models import Action, Recording


def _recording_path(name: str) -> Path:
    safe_name = name.replace(" ", "_")
    return RECORDINGS_DIR / f"{safe_name}.json"


def save_recording(recording: Recording) -> Path:
    payload = {
        "name": recording.name,
        "created_at": recording.created_at,
        "actions": [
            {"type": action.type, "payload": action.payload, "timestamp": action.timestamp, "id": action.id}
            for action in recording.actions
        ],
    }
    path = _recording_path(recording.name)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False))
    return path


def load_recording(name: str) -> Optional[Recording]:
    path = _recording_path(name)
    if not path.exists():
        return None
    data = json.loads(path.read_text())
    recording = Recording(name=data["name"], created_at=data["created_at"])
    for action_data in data["actions"]:
        recording.append(
            Action(
                type=action_data["type"],
                payload=action_data["payload"],
                timestamp=action_data["timestamp"],
                id=action_data["id"],
            )
        )
    return recording


def list_recordings() -> List[str]:
    return [p.stem for p in RECORDINGS_DIR.glob("*.json")]


def delete_action_from_recording(recording_name: str, action_id: str) -> bool:
    """Elimina una acción específica de una grabación por su ID."""
    recording = load_recording(recording_name)
    if not recording:
        return False
    
    original_count = len(recording.actions)
    recording.actions = [a for a in recording.actions if a.id != action_id]
    
    if len(recording.actions) == original_count:
        return False  # No se encontró la acción
    
    save_recording(recording)
    return True


def delete_actions_by_indices(recording_name: str, indices: List[int]) -> bool:
    """Elimina acciones de una grabación por sus índices."""
    recording = load_recording(recording_name)
    if not recording:
        return False
    
    # Ordenar índices en orden descendente para evitar problemas al eliminar
    sorted_indices = sorted(set(indices), reverse=True)
    
    for idx in sorted_indices:
        if 0 <= idx < len(recording.actions):
            recording.actions.pop(idx)
    
    save_recording(recording)
    return True


def insert_delay(recording_name: str, index: int, seconds: float) -> bool:
    """Inserta un delay en una posición específica de la grabación."""
    from .models import Action, ActionType
    import time
    
    recording = load_recording(recording_name)
    if not recording:
        return False
    
    if index < 0 or index > len(recording.actions):
        return False
    
    delay_action = Action(
        type=ActionType.DELAY,
        payload={"seconds": seconds},
        timestamp=time.time()
    )
    
    recording.actions.insert(index, delay_action)
    save_recording(recording)
    return True


def insert_action_at_index(recording_name: str, index: int, action_data: dict) -> bool:
    """Inserta una acción en una posición específica de la grabación."""
    from .models import Action, ActionType
    import time
    
    recording = load_recording(recording_name)
    if not recording:
        return False
    
    if index < 0 or index > len(recording.actions):
        return False
    
    try:
        action_type = ActionType(action_data.get("type"))
        action = Action(
            type=action_type,
            payload=action_data.get("payload", {}),
            timestamp=time.time()
        )
        
        recording.actions.insert(index, action)
        save_recording(recording)
        return True
    except (ValueError, KeyError) as e:
        logger.error(f"Error creando acción: {e}")
        return False