"""Agent suits: kinematic bodies that enact SwarmOpt intent in the ocean.

SwarmOpt is not modified. Each particle's control input is executed by a
suit that feels tides, viscosity (drag), boundaries, and d_min separation.
"""

from woda.agents.boundaries import apply_boundary
from woda.agents.controllers import seek_penny_controls
from woda.agents.fleet import Fleet
from woda.agents.separation import soft_separate
from woda.agents.swimmer import Suit, swim_scale

__all__ = [
    "Suit",
    "Fleet",
    "apply_boundary",
    "soft_separate",
    "swim_scale",
    "seek_penny_controls",
]
