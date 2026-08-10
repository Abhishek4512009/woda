"""Simple suit controllers for demos (before SwarmOpt adapter)."""

from __future__ import annotations

from typing import List, Sequence, Tuple

import numpy as np

from woda.agents.fleet import Fleet
from woda.ocean.simulator import PennyState


def seek_penny_controls(
    fleet: Fleet,
    penny: PennyState,
    gain: float = 1.0,
) -> List[Tuple[float, float]]:
    """Point each suit's intent toward the active penny (unit direction × gain)."""
    if not penny.active:
        return [(0.0, 0.0)] * len(fleet.suits)

    controls: List[Tuple[float, float]] = []
    target = np.array([penny.x, penny.y], dtype=float)
    for suit in fleet.suits:
        delta = target - np.array([suit.x, suit.y], dtype=float)
        dist = float(np.linalg.norm(delta))
        if dist < 1e-9:
            controls.append((0.0, 0.0))
        else:
            direction = delta / dist
            controls.append((float(gain * direction[0]), float(gain * direction[1])))
    return controls
