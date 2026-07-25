"""Single suit: kinematic body enacting swim intent in the ocean."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

import numpy as np

from woda.agents.boundaries import apply_boundary
from woda.ocean.viscosity import ViscosityMap
from woda.world.config import Domain
from woda.world.tide import TideField


def swim_scale(nu: float, nu_ref: float) -> float:
    """Fraction of control authority retained at local viscosity ``nu``.

    ``u_swim = u_ctrl * (ν_ref / (ν_ref + ν))`` — syrup (ν ≫ ν_ref) → ~0.
    """
    if nu_ref < 0:
        raise ValueError("nu_ref must be >= 0")
    if nu < 0:
        raise ValueError("nu must be >= 0")
    denom = nu_ref + nu
    if denom <= 0:
        return 1.0  # both zero: full authority
    return float(nu_ref / denom)


@dataclass
class Suit:
    """Ocean suit wrapping one agent's body.

    SwarmOpt (later) supplies ``u_ctrl``; the suit turns intent into motion
    under tide + drag ∝ ν, then the fleet applies separation.
    """

    x: float
    y: float
    u_ctrl: Tuple[float, float] = (0.0, 0.0)
    max_swim: float = 1.0
    id: int = 0

    def set_control(self, ux: float, uy: float) -> None:
        """Set swim intent, optionally capping magnitude at ``max_swim``."""
        vec = np.array([ux, uy], dtype=float)
        speed = float(np.linalg.norm(vec))
        if self.max_swim > 0 and speed > self.max_swim:
            vec = vec * (self.max_swim / speed)
        self.u_ctrl = (float(vec[0]), float(vec[1]))

    def step(
        self,
        dt: float,
        t: float,
        tide: TideField,
        viscosity: ViscosityMap,
        domain: Domain,
        nu_ref: float,
        boundaries: str = "clamp",
    ) -> Tuple[float, float]:
        """Advance one timestep; return (x, y) after boundaries (pre-separation)."""
        prev_x, prev_y = self.x, self.y
        ux_t, uy_t = tide.velocity_at(self.x, self.y, t)
        nu = viscosity.at(self.x, self.y)
        scale = swim_scale(nu, nu_ref)
        ux_s = self.u_ctrl[0] * scale
        uy_s = self.u_ctrl[1] * scale
        nx = self.x + (ux_t + ux_s) * dt
        ny = self.y + (uy_t + uy_s) * dt
        self.x, self.y = apply_boundary(
            nx, ny, domain, mode=boundaries, prev_x=prev_x, prev_y=prev_y
        )
        return self.x, self.y
