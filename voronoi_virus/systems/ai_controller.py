"""Greedy heuristic AI: sample points and estimate area gain.

This AI uses the VoronoiSystem.distance_buffer to cheaply estimate
how many pixels would switch ownership if a new seed were placed at a
candidate coordinate.
"""
from typing import List, Optional
import random
import numpy as np

from ..entities.seed import Seed
from ..config import AI_SAMPLE_COUNT_MIN, AI_SAMPLE_COUNT_MAX, PLAYER_COLORS
from ..systems.voronoi import VoronoiSystem


class AIController:
    """Greedy sampling AI controller.

    It is independent from rendering and entirely works on numpy buffers
    exposed by VoronoiSystem for fast simulation.
    """

    def __init__(self, width: int, height: int, rng: Optional[random.Random] = None) -> None:
        self.width = width
        self.height = height
        self.rng = rng or random.Random()

    def choose_and_place(self, seeds: List[Seed], voronoi: VoronoiSystem) -> Optional[Seed]:
        """Sample candidate points (50-100) and pick the best gain.

        Returns a new Seed for owner_id=2 or None if no samples.
        """
        sample_count = self.rng.randint(AI_SAMPLE_COUNT_MIN, AI_SAMPLE_COUNT_MAX)
        best_score = -1
        best_coord = None

        # Local references
        xx = voronoi.xx
        yy = voronoi.yy
        current_dist = voronoi.distance_buffer

        for _ in range(sample_count):
            sx = self.rng.randrange(0, self.width)
            sy = self.rng.randrange(0, self.height)

            dx = xx - int(sx)
            dy = yy - int(sy)
            # squared distance (int64)
            dist = dx.astype(np.int64) * dx.astype(np.int64) + dy.astype(np.int64) * dy.astype(np.int64)

            # Pixels that would be claimed: where dist < current_dist
            claimed = dist < current_dist
            gain = int(claimed.sum())

            if gain > best_score:
                best_score = gain
                best_coord = (sx, sy)

        if best_coord is None:
            return None

        sx, sy = best_coord
        return Seed(x=int(sx), y=int(sy), owner_id=2, color=PLAYER_COLORS[2])
