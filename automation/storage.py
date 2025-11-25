from __future__ import annotations

import json
from pathlib import Path
from typing import List, Optional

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
