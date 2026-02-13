from typing import Tuple


def squared_distance(a: Tuple[int, int], b: Tuple[int, int]) -> int:
    """Return squared Euclidean distance between two integer points.

    Kept for small unit tests and clarity; production code uses numpy
    vectorized operations for bulk work.
    """
    dx = int(a[0]) - int(b[0])
    dy = int(a[1]) - int(b[1])
    return dx * dx + dy * dy
