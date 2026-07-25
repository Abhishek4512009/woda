"""Soft minimum-separation projection between suits."""

from __future__ import annotations

from typing import List, Sequence, Tuple

import numpy as np


def soft_separate(
    positions: Sequence[Tuple[float, float]],
    d_min: float,
    iterations: int = 3,
) -> Tuple[List[Tuple[float, float]], int]:
    """Push pairs apart when closer than ``d_min``.

    Returns
    -------
    new_positions :
        Updated coordinates (same length as input).
    violations :
        Number of pairwise distance checks that were below ``d_min``
        across all iterations (secondary metric).
    """
    if d_min <= 0:
        return [tuple(p) for p in positions], 0

    pts = [np.array(p, dtype=float) for p in positions]
    n = len(pts)
    violations = 0

    for _ in range(max(1, iterations)):
        for i in range(n):
            for j in range(i + 1, n):
                delta = pts[j] - pts[i]
                dist = float(np.linalg.norm(delta))
                if dist >= d_min:
                    continue
                violations += 1
                if dist < 1e-12:
                    # coincident: push along a fixed axis
                    push = np.array([d_min / 2.0, 0.0])
                    pts[i] = pts[i] - push
                    pts[j] = pts[j] + push
                else:
                    overlap = 0.5 * (d_min - dist)
                    direction = delta / dist
                    pts[i] = pts[i] - overlap * direction
                    pts[j] = pts[j] + overlap * direction

    return [(float(p[0]), float(p[1])) for p in pts], violations
