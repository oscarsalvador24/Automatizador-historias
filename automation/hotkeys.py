from __future__ import annotations

import threading
from typing import Callable, Dict, Optional

from loguru import logger
from pynput import keyboard


class HotkeyManager:
    """Gestiona atajos de teclado globales para controlar la aplicación."""

    def __init__(self) -> None:
        self._listener: Optional[keyboard.Listener] = None
        self._callbacks: Dict[str, Callable] = {}
        self._running = False

    def register_callback(self, name: str, callback: Callable) -> None:
        """
        Registra un callback con un nombre.
        
        name: identificador del callback (e.g., 'start_recording')
        callback: función a ejecutar
        """
        self._callbacks[name] = callback
        logger.debug(f"Callback registrado: {name}")

    def start(self) -> None:
        """Inicia el listener de teclado con combinaciones específicas."""
        if self._running:
            return

        self._running = True
        
        # Usar GlobalHotKeys para manejar combinaciones de teclas
        from pynput.keyboard import GlobalHotKeys
        
        hotkeys = {
            '<ctrl>+g': lambda: self._execute_callback('start_recording'),
            '<ctrl>+r': lambda: self._execute_callback('start_recording'),  # Alternativa para iniciar grabación
            '<ctrl>+<alt>+i': lambda: self._execute_callback('wait_next_action'),
            '<ctrl>+<alt>+m': lambda: self._execute_callback('capture_mouse_position'),
            '<ctrl>+f': lambda: self._execute_callback('stop_recording'),
            '<ctrl>+<alt>+b': lambda: self._execute_callback('start_automation'),  # Iniciar bucle (Begin)
            '<ctrl>+<shift>+f': lambda: self._execute_callback('stop_playback'),
        }
        
        self._listener = GlobalHotKeys(hotkeys)
        self._listener.start()
        logger.info("HotkeyManager iniciado con atajos globales")

    def stop(self) -> None:
        """Detiene el listener de teclado."""
        if not self._running:
            return

        self._running = False
        if self._listener:
            self._listener.stop()
            self._listener = None
        logger.info("HotkeyManager detenido")

    def _execute_callback(self, name: str) -> None:
        """Ejecuta un callback registrado de forma segura."""
        if name in self._callbacks:
            try:
                # Ejecutar en un nuevo thread para evitar bloquear el listener
                thread = threading.Thread(target=self._callbacks[name], daemon=True)
                thread.start()
            except Exception as e:
                logger.error(f"Error ejecutando callback '{name}': {e}")
        else:
            logger.warning(f"Callback '{name}' no registrado")


# Instancia global
hotkey_manager = HotkeyManager()
