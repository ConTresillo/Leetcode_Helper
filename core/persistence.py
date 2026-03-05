import json
from pathlib import Path
from datetime import datetime
from typing import Optional

from core.state import StateDB


class StatePersistenceError(Exception):
    pass


def save_state(state: StateDB, path: Path) -> None:
    """
    Persist StateDB to disk as JSON.
    """
    try:
        state.last_updated = datetime.utcnow()

        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as f:
            json.dump(
                state.model_dump(),
                f,
                indent=2,
                default=str,  # datetime safety
            )
    except Exception as e:
        raise StatePersistenceError(
            f"Failed to save state: {e}"
        ) from e


def load_state(path: Path) -> Optional[StateDB]:
    """
    Load StateDB from disk.
    Returns None if file does not exist.
    """
    if not path.exists():
        return None

    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        return StateDB.model_validate(data)
    except Exception as e:
        raise StatePersistenceError(
            f"Failed to load state: {e}"
        ) from e
