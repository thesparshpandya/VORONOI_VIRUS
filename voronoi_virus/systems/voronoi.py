"""Brute-force Voronoi tessellation implementation.

This uses a per-pixel, squared-distance approach and reuses buffers to
minimize allocations. The coordinate grid is precomputed for performance.
"""
from typing import List
import numpy as np

from ..entities.seed import Seed


class VoronoiSystem:
    """Maintain owner buffer and distance buffer for an integer pixel grid.

    Public attributes:
        owner_buffer: 2D numpy array (height, width) of int owner ids
        distance_buffer: 2D numpy array of squared distances to nearest seed
    """

    def __init__(self, width: int, height: int) -> None:
        self.width = width
        self.height = height

        # Precompute coordinate grids (y,x) shapes => (height, width)
        # Use int32 to keep memory reasonable.
        self.yy, self.xx = np.indices((self.height, self.width), dtype=np.int32)

        # Buffers reused between recomputations
        self.owner_buffer = np.zeros((self.height, self.width), dtype=np.int16)
        # large initial distance; use int64 to avoid overflow
        self.distance_buffer = np.full((self.height, self.width), np.iinfo(np.int64).max, dtype=np.int64)

    def recompute(self, seeds: List[Seed]) -> None:
        """Recompute owner and distance buffers given a list of Seed objects.

        Algorithm: for each seed, compute squared distance to all pixels and
        update pixels where this seed is closer than previous nearest.
        Complexity: O(num_seeds * width * height) — brute force.
        """
        # Reset buffers in-place
        self.owner_buffer.fill(0)
        # Reset distances to a large number
        self.distance_buffer.fill(np.iinfo(np.int64).max)

        # Vectorized per-seed updates
        for s in seeds:
            dx = self.xx - int(s.x)
            dy = self.yy - int(s.y)
            dist = dx.astype(np.int64) * dx.astype(np.int64) + dy.astype(np.int64) * dy.astype(np.int64)

            # Find where this seed is closer
            mask = dist < self.distance_buffer
            if mask.any():
                # Update distances and owners where appropriate
                self.distance_buffer[mask] = dist[mask]
                self.owner_buffer[mask] = int(s.owner_id)
