from dataclasses import dataclass
from typing import Tuple


@dataclass(frozen=True)
class Seed:
    """Represents a placed seed (site) in the Voronoi field.

    Attributes:
        x: X coordinate (int, pixel-space)
        y: Y coordinate (int, pixel-space)
        owner_id: integer owner id (1 human, 2 ai)
        color: RGB tuple used for rendering
    """

    x: int
    y: int
    owner_id: int
    color: Tuple[int, int, int]
