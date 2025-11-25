from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
RECORDINGS_DIR = DATA_DIR / "recordings"
LOGS_DIR = DATA_DIR / "logs"

RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)
LOGS_DIR.mkdir(parents=True, exist_ok=True)

DEFAULT_RECORDING_NAME = "ultima_grabacion"
EXCEL_FILENAME = "Historias_Clinicas_a_descargar.xlsx"
EXCEL_EXPECTED_COLUMN = "NHC"

# Tiempos de espera (segundos)
DEFAULT_CLICK_DELAY = 0.15
DEFAULT_MOVE_DURATION = 0.12
DEFAULT_STEP_TIMEOUT = 15.0

# Clave para buscar placeholders que se sustituyen por los valores del Excel
PLACEHOLDER_PATTERN = "{NHC}"
