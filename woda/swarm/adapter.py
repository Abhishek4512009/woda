"""Thin SwarmOpt → suit adapter.

SwarmOpt is not modified. PSO velocity becomes swim intent (u_ctrl); the
suit + ocean apply tides, drag ∝ ν, boundaries, and d_min.
"""

from __future__ import annotations

from typing import List, Optional, Tuple

import numpy as np

from woda.agents.fleet import Fleet
from woda.ocean.simulator import PennyState
from woda.world.config import Domain


def swarmopt_available() -> bool:
    try:
        import swarmopt  # noqa: F401

        return True
    except ImportError:
        return False


class SwarmOptController:
    """Per-step controller: one PSO update → velocity as suit intent."""

    def __init__(
        self,
        n_agents: int,
        domain: Domain,
        *,
        algo: str = "global",
        c1: float = 2.0,
        c2: float = 2.0,
        w: float = 0.9,
        name: Optional[str] = None,
    ):
        if not swarmopt_available():
            raise ImportError(
                "swarmopt is not installed; pip install -e ../swarmopt"
            )
        from swarmopt import Swarm

        self.name = name or f"swarmopt_{algo}"
        self.algo = algo
        self._epoch = 0
        self._target = np.array([0.0, 0.0], dtype=float)

        lo = min(domain.x_min, domain.y_min)
        hi = max(domain.x_max, domain.y_max)

        def _obj(pos: np.ndarray) -> float:
            return float(np.linalg.norm(pos - self._target))

        self.swarm = Swarm(
            n_particles=n_agents,
            dims=2,
            c1=c1,
            c2=c2,
            w=w,
            epochs=10_000,
            obj_func=_obj,
            algo=algo,
            velocity_clamp=(lo, hi),
        )

    def bind_fleet(self, fleet: Fleet) -> None:
        """Initialize particle positions from current suit locations."""
        for particle, suit in zip(self.swarm.swarm, fleet.suits):
            particle.pos = np.array([suit.x, suit.y], dtype=float)
            particle.best_pos = particle.pos.copy()
            particle.best_cost = float(
                np.linalg.norm(particle.pos - self._target)
            )

    def __call__(
        self, fleet: Fleet, penny: PennyState
    ) -> List[Tuple[float, float]]:
        if penny.active:
            self._target = np.array([penny.x, penny.y], dtype=float)

        for particle, suit in zip(self.swarm.swarm, fleet.suits):
            particle.pos = np.array([suit.x, suit.y], dtype=float)

        for particle in self.swarm.swarm:
            particle.update(self._epoch)
        if hasattr(self.swarm, "update_local_best_pos"):
            self.swarm.update_local_best_pos()
        self.swarm.update_global_best_pos()
        if hasattr(self.swarm, "update_global_worst_pos"):
            self.swarm.update_global_worst_pos()
        self._epoch += 1

        controls: List[Tuple[float, float]] = []
        for particle, suit in zip(self.swarm.swarm, fleet.suits):
            controls.append(
                (float(particle.velocity[0]), float(particle.velocity[1]))
            )
            particle.pos = np.array([suit.x, suit.y], dtype=float)
        return controls


def make_swarmopt_controller(
    fleet: Fleet,
    domain: Domain,
    *,
    algo: str = "global",
    **kwargs,
) -> SwarmOptController:
    ctrl = SwarmOptController(
        n_agents=len(fleet.suits), domain=domain, algo=algo, **kwargs
    )
    ctrl.bind_fleet(fleet)
    return ctrl
