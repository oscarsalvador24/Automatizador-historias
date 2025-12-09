from __future__ import annotations

import threading
import time
from typing import Dict

import pyautogui
import pyperclip
from loguru import logger

from backend import config
from .models import Action, ActionType, Recording


SPECIAL_KEYS = {
    "Key.enter": "enter",
    "Key.tab": "tab",
    "Key.shift": "shift",
    "Key.shift_r": "shift",
    "Key.ctrl": "ctrl",
    "Key.ctrl_r": "ctrl",
    "Key.alt": "alt",
    "Key.alt_r": "alt",
    "Key.backspace": "backspace",
    "Key.delete": "delete",
    "Key.space": "space",
    "Key.esc": "esc",
}


class ActionPlayer:
    def __init__(self) -> None:
        pyautogui.FAILSAFE = True
        self._stop_flag = threading.Event()
        self._is_playing = False

    @property
    def is_playing(self) -> bool:
        return self._is_playing

    def stop(self) -> None:
        """Detiene la reproducción actual."""
        logger.info("Solicitud de detención de reproducción")
        self._stop_flag.set()

    def play(self, recording: Recording, replacements: Dict[str, str]) -> None:
        logger.info("Ejecutando grabación '{}'", recording.name)
        self._is_playing = True
        self._stop_flag.clear()
        
        try:
            for action in recording.actions:
                if self._stop_flag.is_set():
                    logger.warning("Reproducción detenida por el usuario")
                    break
                self._execute(action, replacements)
        finally:
            self._is_playing = False
            self._stop_flag.clear()

    def _execute(self, action: Action, replacements: Dict[str, str]) -> None:
        payload = self._apply_replacements(action.payload, replacements)

        if action.type == ActionType.DELAY:
            time.sleep(payload.get("seconds", config.DEFAULT_CLICK_DELAY))
            return

        if action.type == ActionType.MOUSE_MOVE:
            pyautogui.moveTo(payload["x"], payload["y"], duration=config.DEFAULT_MOVE_DURATION)
            return

        if action.type == ActionType.MOUSE_CLICK:
            if payload.get("button") == "scroll":
                pyautogui.scroll(payload.get("dy", 0))
            else:
                # pyautogui.click ya mueve el ratón y hace click en una sola operación
                # Con DEFAULT_MOVE_DURATION = 0.0, el movimiento es instantáneo
                button = self._normalize_button(payload.get("button", "Button.left"))
                # Movimiento instantáneo (duration=0) + click rápido
                pyautogui.moveTo(payload["x"], payload["y"], duration=0.0)
                pyautogui.click(payload["x"], payload["y"], button=button, duration=config.DEFAULT_CLICK_DELAY)
            return

        if action.type == ActionType.KEYBOARD:
            # Manejar combinaciones de teclas (Ctrl+C, etc.)
            if payload.get("combination"):
                # Usar la combinación directamente si está disponible
                combo = payload["combination"]
                parts = combo.split("+")
                pyautogui.hotkey(*parts)
            elif payload.get("modifiers"):
                # Construir combinación desde modificadores + tecla
                modifiers = payload.get("modifiers", [])
                main_key = payload.get("key", "")
                if modifiers and main_key:
                    pyautogui.hotkey(*modifiers, main_key)
                elif main_key:
                    pyautogui.press(main_key)
            else:
                # Formato simple: solo "key"
                key = payload.get("key", "")
                # Mapear teclas especiales
                if key in SPECIAL_KEYS:
                    pyautogui.press(SPECIAL_KEYS[key])
                elif len(key) == 1:
                    pyautogui.press(key)
                else:
                    pyautogui.press(key)
            return

        if action.type == ActionType.CLIPBOARD:
            text = payload.get("text", "")
            pyperclip.copy(text)
            pyautogui.hotkey("ctrl", "v")
            return

        logger.warning("Acción no soportada: {}", action.type)

    @staticmethod
    def _normalize_button(button: str) -> str:
        if "right" in button:
            return "right"
        if "middle" in button:
            return "middle"
        return "left"

    @staticmethod
    def _apply_replacements(payload: Dict[str, str], replacements: Dict[str, str]) -> Dict[str, str]:
        result = {}
        for key, value in payload.items():
            if isinstance(value, str):
                new_value = value
                for placeholder, real_value in replacements.items():
                    new_value = new_value.replace(placeholder, real_value)
                result[key] = new_value
            else:
                result[key] = value
        return result
