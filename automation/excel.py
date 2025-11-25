from __future__ import annotations

from pathlib import Path
from typing import List

import pandas as pd

from backend.config import EXCEL_EXPECTED_COLUMN


class ExcelFormatError(ValueError):
    """Se lanza cuando el Excel no contiene la estructura esperada."""


def read_nhc_values(path: Path) -> List[str]:
    if not path.exists():
        raise FileNotFoundError(f"No se encontró el Excel en {path}")

    df = pd.read_excel(path)
    if EXCEL_EXPECTED_COLUMN not in df.columns:
        raise ExcelFormatError(
            f"La columna obligatoria '{EXCEL_EXPECTED_COLUMN}' no está presente. " f"Columnas disponibles: {list(df.columns)}"
        )

    series = df[EXCEL_EXPECTED_COLUMN].dropna()
    return [str(value).strip() for value in series.tolist() if str(value).strip()]
