from __future__ import annotations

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

    def play(self, recording: Recording, replacements: Dict[str, str]) -> None:
        logger.info("Ejecutando grabación '{}'", recording.name)
        for action in recording.actions:
            self._execute(action, replacements)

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
                button = self._normalize_button(payload.get("button", "Button.left"))
                pyautogui.click(payload["x"], payload["y"], button=button, duration=config.DEFAULT_CLICK_DELAY)
            return

        if action.type == ActionType.KEYBOARD:
            key = payload.get("key", "")
            if len(key) == 1:
                pyautogui.press(key)
            else:
                pyautogui.press(SPECIAL_KEYS.get(key, key))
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
