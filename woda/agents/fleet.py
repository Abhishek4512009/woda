"""Fleet of suits sharing an ocean; applies d_min after motion."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Sequence, Tuple

import numpy as np

from woda.agents.boundaries import apply_boundary
from woda.agents.separation import soft_separate
from woda.agents.swimmer import Suit
from woda.ocean.viscosity import ViscosityMap
from woda.world.config import AgentConfig, Domain
from woda.world.tide import TideField


@dataclass
class Fleet:
    """Collection of suits stepped together in one ocean."""

    suits: List[Suit]
    agent_cfg: AgentConfig
    domain: Domain
    last_violations: int = 0

    @classmethod
    def spawn(
        cls,
        agent_cfg: AgentConfig,
        domain: Domain,
        positions: Optional[Sequence[Tuple[float, float]]] = None,
        rng: Optional[np.random.Generator] = None,
    ) -> "Fleet":
        """Create ``agent_cfg.n`` suits at given or random positions."""
        rng = rng or np.random.default_rng(0)
        n = agent_cfg.n
        if positions is None:
            xs = rng.uniform(domain.x_min, domain.x_max, size=n)
            ys = rng.uniform(domain.y_min, domain.y_max, size=n)
            positions = list(zip(xs.tolist(), ys.tolist()))
        if len(positions) != n:
            raise ValueError(f"Expected {n} positions, got {len(positions)}")

        suits = [
            Suit(
                x=float(x),
                y=float(y),
                max_swim=agent_cfg.max_swim,
                id=i,
            )
            for i, (x, y) in enumerate(positions)
        ]
        return cls(suits=suits, agent_cfg=agent_cfg, domain=domain)

    @property
    def positions(self) -> np.ndarray:
        return np.array([[s.x, s.y] for s in self.suits], dtype=float)

    def set_controls(self, controls: Sequence[Tuple[float, float]]) -> None:
        if len(controls) != len(self.suits):
            raise ValueError("controls length must match fleet size")
        for suit, (ux, uy) in zip(self.suits, controls):
            suit.set_control(ux, uy)

    def step(
        self,
        dt: float,
        t: float,
        tide: TideField,
        viscosity: ViscosityMap,
    ) -> int:
        """Move all suits, re-apply boundaries after separation, return violations."""
        cfg = self.agent_cfg
        for suit in self.suits:
            suit.step(
                dt=dt,
                t=t,
                tide=tide,
                viscosity=viscosity,
                domain=self.domain,
                nu_ref=cfg.nu_ref,
                boundaries=cfg.boundaries,
            )

        coords = [(s.x, s.y) for s in self.suits]
        separated, violations = soft_separate(coords, cfg.d_min)
        self.last_violations = violations

        for suit, (x, y) in zip(self.suits, separated):
            # Separation can push outside the box; enforce boundaries again
            suit.x, suit.y = apply_boundary(
                x, y, self.domain, mode=cfg.boundaries, prev_x=suit.x, prev_y=suit.y
            )
        return violations
