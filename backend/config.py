"""Only the process owner can select the notes directory and model server."""

import os
from pathlib import Path

from edgemind import DEFAULT_NOTES

FRONTEND = Path(__file__).resolve().parents[1] / "frontend"
NOTES = Path(os.getenv("EDGEMIND_DOCS") or DEFAULT_NOTES).expanduser().resolve()
MODEL = os.getenv("EDGEMIND_MODEL", "").strip()
MODEL_PORT = int(os.getenv("EDGEMIND_MODEL_PORT", "8080"))
if not 1 <= MODEL_PORT <= 65535:
    raise ValueError("EDGEMIND_MODEL_PORT must be between 1 and 65535")
