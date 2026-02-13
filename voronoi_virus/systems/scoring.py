"""Linear area counting scoring system.

Performs an O(N) pass over the owner buffer to produce pixel counts.
"""
from typing import Dict
import numpy as np


class ScoringSystem:
    """Keep counts per owner id and provide simple utilities."""

    def __init__(self) -> None:
        self.scores: Dict[int, int] = {}

    def update_from_owner_buffer(self, owner_buffer: "np.ndarray") -> None:
        """Count pixel frequency for each owner id using a single pass.

        Uses numpy.bincount for efficiency; works for non-negative integer owners.
        """
        flat = owner_buffer.ravel()
        if flat.size == 0:
            self.scores = {}
            return

        counts = np.bincount(flat.astype(np.int64))
        # Convert to dict (skip zero-owner if you want to include 0 remove this filter)
        self.scores = {int(i): int(counts[i]) for i in range(len(counts)) if counts[i] > 0}

    def get_scores(self) -> Dict[int, int]:
        return dict(self.scores)
