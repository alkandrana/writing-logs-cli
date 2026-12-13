import json
import os
import sys
from pathlib import Path





def get_store_path() -> Path:
    # Prefer XDG_STATE_HOME; fallback to ~/.local/state; then ~/.wlogs if needed.
    xdg_state = os.getenv("XDG_STATE_HOME")
    if xdg_state:
        root = Path(xdg_state)
    else:
        root = Path.home() / ".local" / "state"

    path = root / "wlogs"
    path.parent.mkdir(parents=True, exist_ok=True)
    return path
