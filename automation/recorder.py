from __future__ import annotations

import threading
import time
from typing import Optional

from loguru import logger
from pynput import keyboard, mouse

from .models import Action, ActionType, Recording


class ActionRecorder:
    """Gestiona la captura de movimientos, clics y teclas."""

    def __init__(self) -> None:
        self._recording: Optional[Recording] = None
        self._mouse_listener: Optional[mouse.Listener] = None
        self._keyboard_listener: Optional[keyboard.Listener] = None
        self._lock = threading.Lock()
        self._last_timestamp = time.time()

    @property
    def is_running(self) -> bool:
        return self._recording is not None

    def start(self, name: str) -> Recording:
        with self._lock:
            if self._recording:
                raise RuntimeError("Ya hay una grabación en curso")

            self._recording = Recording(name=name)
            self._last_timestamp = time.time()
            self._mouse_listener = mouse.Listener(on_move=self._on_move, on_click=self._on_click, on_scroll=self._on_scroll)
            self._keyboard_listener = keyboard.Listener(on_press=self._on_press)
            self._mouse_listener.start()
            self._keyboard_listener.start()
            logger.info("Grabación iniciada: {}", name)
            return self._recording

    def stop(self) -> Recording:
        with self._lock:
            if not self._recording:
                raise RuntimeError("No hay grabación activa")

            if self._mouse_listener:
                self._mouse_listener.stop()
                self._mouse_listener = None
            if self._keyboard_listener:
                self._keyboard_listener.stop()
                self._keyboard_listener = None

            recording = self._recording
            self._recording = None
            logger.info("Grabación detenida: {}", recording.name)
            return recording

    # Eventos
    def _record_delay(self) -> None:
        now = time.time()
        delta = now - self._last_timestamp
        self._last_timestamp = now
        if delta >= 0.05 and self._recording:
            self._recording.append(Action(type=ActionType.DELAY, payload={"seconds": round(delta, 3)}))

    def _on_move(self, x: int, y: int) -> None:
        if not self._recording:
            return
        self._record_delay()
        self._recording.append(Action(type=ActionType.MOUSE_MOVE, payload={"x": x, "y": y}))

    def _on_click(self, x: int, y: int, button, pressed: bool) -> None:
        if not self._recording or not pressed:
            return
        self._record_delay()
        self._recording.append(Action(type=ActionType.MOUSE_CLICK, payload={"x": x, "y": y, "button": str(button)}))

    def _on_scroll(self, x: int, y: int, dx: int, dy: int) -> None:
        if not self._recording:
            return
        self._record_delay()
        self._recording.append(Action(type=ActionType.MOUSE_CLICK, payload={"x": x, "y": y, "button": "scroll", "dx": dx, "dy": dy}))

    def _on_press(self, key) -> None:
        if not self._recording:
            return
        self._record_delay()
        try:
            key_str = key.char if hasattr(key, "char") and key.char else str(key)
        except AttributeError:
            key_str = str(key)
        self._recording.append(Action(type=ActionType.KEYBOARD, payload={"key": key_str}))
