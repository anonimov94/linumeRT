# Model-Author: Claude. Sesja 034: dane narzędzia dla dialogu ręcznego M6.
"""Odczyt jednego narzędzia z ToolDB (tylko do odczytu, bez czekania na blokadę).

Wywołanie następuje w wątku bramy, który podtrzymuje sygnał życia HAL, dlatego
zajęta baza daje od razu ``error`` zamiast wstrzymywać pętlę.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

from linumert.tools.db import ToolDB


class ToolInfo:
    def __init__(self, path: Path):
        self.path = path

    def __call__(self, number: int) -> dict:
        try:
            with ToolDB(self.path, readonly=True, timeout=0) as db:
                tool = db.get(number)
        except (OSError, sqlite3.Error, ValueError, KeyError, TypeError):
            return {"status": "error"}
        if tool is None:
            return {"status": "missing"}
        return {"status": "ok", "type": tool.type, "d": tool.tool_diameter(),
                "l": tool.offsets.get("Z"), "description": tool.description}
