"""SwarmOpt ↔ WODA suit adapter (thin; does not modify SwarmOpt)."""

from woda.swarm.adapter import (
    SwarmOptController,
    make_swarmopt_controller,
    swarmopt_available,
)

__all__ = [
    "SwarmOptController",
    "make_swarmopt_controller",
    "swarmopt_available",
]
