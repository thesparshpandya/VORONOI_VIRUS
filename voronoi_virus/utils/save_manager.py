"""Persistent save manager for high score storage.

Stores a simple JSON file with highest player percentage.
"""
import json
import os
from typing import Optional


def _get_save_path() -> str:
    # Place save file in package root (voronoi_virus/save_data.json)
    base = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    return os.path.join(base, "save_data.json")


def load_high_score() -> float:
    """Load the high score (player percentage). Returns 0.0 if missing or invalid."""
    path = _get_save_path()
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            score = float(data.get("high_score", 0.0))
            return score
    except FileNotFoundError:
        return 0.0
    except Exception:
        return 0.0


def save_high_score(score: float) -> None:
    """Save the high score (player percentage) into JSON file.

    Overwrites previous file. Caller should handle exceptions if desired.
    """
    path = _get_save_path()
    data = {"high_score": float(score)}
    # Ensure directory exists (should already) then write atomically
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)
