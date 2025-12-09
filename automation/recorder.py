from __future__ import annotations

import threading
import time
from typing import Optional, Set

import pyautogui
from loguru import logger
from pynput import keyboard, mouse

from .models import Action, ActionType, Recording


class ActionRecorder:
    """Gestiona la captura manual de acciones controladas por el usuario."""

    def __init__(self) -> None:
        self._recording: Optional[Recording] = None
        self._mouse_listener: Optional[mouse.Listener] = None
        self._keyboard_listener: Optional[keyboard.Listener] = None
        self._lock = threading.Lock()
        self._last_timestamp = time.time()
        
        # Modo espera: cuando está True, captura la siguiente acción
        self._waiting_for_action = False
        self._captured_action = None
        self._action_captured = threading.Event()
        
        # Para capturar combinaciones de teclas (Ctrl+C, etc.)
        self._pressed_modifiers: Set[str] = set()

    @property
    def is_running(self) -> bool:
        return self._recording is not None

    @property
    def is_waiting_for_action(self) -> bool:
        """Indica si está esperando a que el usuario ejecute una acción."""
        return self._waiting_for_action

    def start(self, name: str) -> Recording:
        """
        Inicia la grabación en modo manual.
        NO graba automáticamente, solo cuando se solicita con hotkeys.
        """
        with self._lock:
            if self._recording:
                raise RuntimeError("Ya hay una grabación en curso")

            self._recording = Recording(name=name)
            self._waiting_for_action = False
            self._pressed_modifiers.clear()
            
            # Iniciar listeners pero no grabarán nada automáticamente
            # Solo grabarán cuando _waiting_for_action esté activo
            self._mouse_listener = mouse.Listener(
                on_click=self._on_click,
                on_scroll=self._on_scroll
            )
            self._keyboard_listener = keyboard.Listener(
                on_press=self._on_press,
                on_release=self._on_release
            )
            self._mouse_listener.start()
            self._keyboard_listener.start()
            
            logger.info("🎬 Grabación iniciada: {} (modo manual)", name)
            logger.info("💡 Usa Ctrl+Alt+I para grabar siguiente acción")
            logger.info("💡 Usa Ctrl+Alt+M para grabar posición del ratón")
            return self._recording

    def stop(self) -> Recording:
        with self._lock:
            if not self._recording:
                raise RuntimeError("No hay grabación activa")

            self._waiting_for_action = False
            self._pressed_modifiers.clear()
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

    def capture_mouse_position(self) -> bool:
        """
        Captura la posición actual del ratón (sin click).
        Se llama con Ctrl+Alt+M.
        """
        with self._lock:
            if not self._recording:
                logger.warning("No hay grabación activa")
                return False
            
            x, y = pyautogui.position()
            self._recording.append(Action(
                type=ActionType.MOUSE_MOVE,
                payload={"x": x, "y": y}
            ))
            logger.info("📍 Posición del ratón guardada: ({}, {})", x, y)
            return True

    def wait_for_next_action(self, timeout: float = 10.0) -> bool:
        """
        Activa el modo espera para capturar la siguiente acción del usuario.
        Se llama con Ctrl+Alt+I. La acción capturada se añade automáticamente a la grabación.
        
        Args:
            timeout: Tiempo máximo de espera en segundos
            
        Returns:
            True si se capturó una acción, False si se agotó el tiempo
        """
        with self._lock:
            if not self._recording:
                logger.warning("No hay grabación activa")
                return False
            
            if self._waiting_for_action:
                logger.warning("Ya está esperando una acción")
                return False
            
            self._waiting_for_action = True
            self._captured_action = None
            self._action_captured.clear()
            self._pressed_modifiers.clear()
        
        logger.info("⏳ Esperando acción del usuario... (timeout: {}s)", timeout)
        logger.info("💡 Presiona una tecla, combinación de teclas o haz un click ahora")
        
        # Esperar a que se capture una acción o se agote el tiempo
        captured = self._action_captured.wait(timeout=timeout)
        
        with self._lock:
            self._waiting_for_action = False
            self._pressed_modifiers.clear()
        
        if captured:
            logger.info("✅ Acción capturada y guardada")
            return True
        else:
            logger.warning("⏱️  Tiempo de espera agotado, no se capturó ninguna acción")
            return False

    def _on_click(self, x: int, y: int, button, pressed: bool) -> None:
        """Solo graba si está en modo espera. NO añade delays automáticos."""
        if not self._recording or not pressed:
            return
        
        if not self._waiting_for_action:
            return  # Ignorar clics si no estamos esperando
        
        # Capturar esta acción (sin delay automático)
        action = Action(
            type=ActionType.MOUSE_CLICK,
            payload={"x": x, "y": y, "button": str(button)}
        )
        self._handle_captured_action(action)

    def _on_scroll(self, x: int, y: int, dx: int, dy: int) -> None:
        """Solo graba si está en modo espera. NO añade delays automáticos."""
        if not self._recording:
            return
        
        if not self._waiting_for_action:
            return  # Ignorar scroll si no estamos esperando
        
        action = Action(
            type=ActionType.MOUSE_CLICK,
            payload={"x": x, "y": y, "button": "scroll", "dx": dx, "dy": dy}
        )
        self._handle_captured_action(action)

    def _on_press(self, key) -> None:
        """Captura teclas individuales o combinaciones cuando está en modo espera."""
        if not self._recording:
            return
        
        if not self._waiting_for_action:
            return  # No hacer nada si no estamos esperando
        
        # Identificar el tipo de tecla
        try:
            # Verificar si es una tecla con carácter (letra, número, etc.)
            if hasattr(key, "char") and key.char:
                key_char = key.char.lower()
                key_name = None
            else:
                # Es una tecla especial (Key.ctrl, Key.enter, etc.)
                key_char = None
                key_str = str(key)
                key_name = key_str.replace("Key.", "").lower()
        except AttributeError:
            key_char = None
            key_name = str(key).replace("Key.", "").lower()
        
        # Si es un modificador, solo rastrearlo y esperar la siguiente tecla
        if key_name in ["ctrl", "ctrl_l", "ctrl_r", "alt", "alt_l", "alt_r", "shift", "shift_l", "shift_r"]:
            self._track_modifiers(key, True)
            return  # No capturar solo modificadores, esperar la combinación completa
        
        # Obtener modificadores actuales
        with self._lock:
            modifiers = list(self._pressed_modifiers)
        
        # Construir payload según el tipo de tecla
        payload = {}
        
        if modifiers and key_char:
            # Combinación de teclas: Ctrl+C, Alt+F, etc.
            payload = {
                "key": key_char,
                "modifiers": modifiers,
                "combination": "+".join(modifiers + [key_char])
            }
        elif modifiers and key_name:
            # Combinación con tecla especial: Ctrl+Enter, Shift+Tab, etc.
            payload = {
                "key": key_name,
                "modifiers": modifiers,
                "combination": "+".join(modifiers + [key_name])
            }
        elif key_char:
            # Tecla simple (letra, número, etc.)
            payload = {"key": key_char}
        elif key_name:
            # Tecla especial sola (Enter, Tab, etc.)
            payload = {"key": key_name}
        else:
            return  # No capturar si no podemos identificar la tecla
        
        action = Action(
            type=ActionType.KEYBOARD,
            payload=payload
        )
        self._handle_captured_action(action)

    def _on_release(self, key) -> None:
        """Rastrea cuando se sueltan las teclas."""
        self._track_modifiers(key, False)

    def _track_modifiers(self, key, pressed: bool) -> None:
        """Rastrea qué modificadores están presionados."""
        try:
            key_str = str(key).replace("Key.", "").lower()
        except:
            return
        
        # Mapear nombres a versiones estándar
        modifier_map = {
            "ctrl": "ctrl",
            "ctrl_l": "ctrl",
            "ctrl_r": "ctrl",
            "alt": "alt",
            "alt_l": "alt",
            "alt_r": "alt",
            "shift": "shift",
            "shift_l": "shift",
            "shift_r": "shift",
        }
        
        modifier = modifier_map.get(key_str)
        if modifier:
            with self._lock:
                if pressed:
                    self._pressed_modifiers.add(modifier)
                else:
                    self._pressed_modifiers.discard(modifier)

    def _handle_captured_action(self, action: Action) -> None:
        """Guarda la acción capturada y notifica. NO añade delays automáticos."""
        with self._lock:
            if not self._recording:
                return
            
            # Añadir a la grabación (sin delay automático)
            self._recording.append(action)
            
            # Guardar y notificar
            self._captured_action = action
            self._waiting_for_action = False
            self._pressed_modifiers.clear()
            self._action_captured.set()
        
        logger.debug("Acción guardada: {} - {}", action.type, action.payload)
