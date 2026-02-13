"""Configuration constants for the Voronoi Virus prototype."""
from typing import Tuple

# Window / grid size
WIDTH: int = 800
HEIGHT: int = 600

# Game rules
MAX_TURNS_PER_PLAYER: int = 20

# AI parameters
AI_SAMPLE_COUNT_MIN: int = 50
AI_SAMPLE_COUNT_MAX: int = 100

# Colors (RGB)
PLAYER_COLORS: dict = {
    1: (30, 144, 255),  # DodgerBlue - human
    2: (220, 20, 60),   # Crimson - AI
    0: (0, 0, 0),       # background / unclaimed
}

BACKGROUND_COLOR: Tuple[int, int, int] = (10, 10, 10)
