from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List
import time
import uuid


class ActionType(str, Enum):
    MOUSE_MOVE = "mouse_move"
    MOUSE_CLICK = "mouse_click"
    KEYBOARD = "keyboard"
    DELAY = "delay"
    CLIPBOARD = "clipboard"


@dataclass
class Action:
    type: ActionType
    payload: Dict[str, Any]
    timestamp: float = field(default_factory=time.time)
    id: str = field(default_factory=lambda: uuid.uuid4().hex)


@dataclass
class Recording:
    name: str
    actions: List[Action] = field(default_factory=list)
    created_at: float = field(default_factory=time.time)

    def append(self, action: Action) -> None:
        self.actions.append(action)

    def is_empty(self) -> bool:
        return not self.actions
