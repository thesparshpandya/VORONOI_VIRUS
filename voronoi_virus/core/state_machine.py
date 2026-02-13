from enum import Enum, auto


class GameState(Enum):
    """Simple game state machine for the prototype."""

    INITIALIZING = auto()
    MAIN_MENU = auto()
    HOW_TO_PLAY = auto()
    PLAYING = auto()
    WAITING_FOR_INPUT = auto()  # waiting for human click (in-play)
    PROCESSING = auto()         # processing AI / recompute
    RENDERING = auto()
    GAME_OVER = auto()
