from pathlib import Path
import os
import sys

APP_NAME = "AutoHistorias"


def _resolve_base_dir() -> Path:
    """Ubicación del código (cambia en modo PyInstaller)."""
    bundle_dir = getattr(sys, "_MEIPASS", None)
    if bundle_dir:
        return Path(bundle_dir)
    return Path(__file__).resolve().parent.parent


def _resolve_data_dir(base_dir: Path) -> Path:
    """Directorio donde se guardan grabaciones y logs."""
    if getattr(sys, "_MEIPASS", None):
        portable_root = Path(os.environ.get("APPDATA") or Path.home() / f".{APP_NAME}")
        return portable_root / APP_NAME
    return base_dir / "data"


BASE_DIR = _resolve_base_dir()
DATA_DIR = _resolve_data_dir(BASE_DIR)
RECORDINGS_DIR = DATA_DIR / "recordings"
LOGS_DIR = DATA_DIR / "logs"

RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)
LOGS_DIR.mkdir(parents=True, exist_ok=True)

DEFAULT_RECORDING_NAME = "ultima_grabacion"
EXCEL_FILENAME = "Historias_Clinicas_a_descargar.xlsx"
EXCEL_EXPECTED_COLUMN = "NHC"

# Tiempos de espera (segundos)
DEFAULT_CLICK_DELAY = 0.15
DEFAULT_MOVE_DURATION = 0.0  # Movimiento instantáneo
DEFAULT_STEP_TIMEOUT = 15.0

# Clave para buscar placeholders que se sustituyen por los valores del Excel
PLACEHOLDER_PATTERN = "{NHC}"
