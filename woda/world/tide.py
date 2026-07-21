"""Superposed harmonic tide velocity field.

    u_tide(x, y, t) = Σᵢ Aᵢ(x, y) · sin(ωᵢ t + φᵢ)

Spatial patterns Aᵢ are deterministic basis fields (uniform, shear, gyre).
"""

from __future__ import annotations

from typing import Sequence, Tuple

import numpy as np

from woda.world.config import Domain, Moon


class TideField:
    """Evaluate the 8-harmonic (or N-moon) kinematic tide on the domain grid."""

    def __init__(self, domain: Domain, moons: Sequence[Moon]):
        self.domain = domain
        self.moons = tuple(moons)
        self._x, self._y = self._build_grid(domain)
        # Precompute spatial basis A_i(x,y) as (ux, uy) grids per moon
        self._basis: Tuple[Tuple[np.ndarray, np.ndarray], ...] = tuple(
            self._spatial_basis(moon) for moon in self.moons
        )

    @staticmethod
    def _build_grid(domain: Domain) -> Tuple[np.ndarray, np.ndarray]:
        xs = np.linspace(domain.x_min, domain.x_max, domain.nx)
        ys = np.linspace(domain.y_min, domain.y_max, domain.ny)
        return np.meshgrid(xs, ys, indexing="xy")

    @property
    def X(self) -> np.ndarray:
        return self._x

    @property
    def Y(self) -> np.ndarray:
        return self._y

    def _spatial_basis(self, moon: Moon) -> Tuple[np.ndarray, np.ndarray]:
        d = self.domain
        x_norm = (self._x - d.x_min) / d.width
        y_norm = (self._y - d.y_min) / d.height
        # Centered coords in [-0.5, 0.5] for gyre
        xc = x_norm - 0.5
        yc = y_norm - 0.5
        a = moon.amplitude

        if moon.pattern == "uniform":
            ux = np.full_like(self._x, a * moon.ux)
            uy = np.full_like(self._y, a * moon.uy)
        elif moon.pattern == "shear_x":
            ux = a * y_norm
            uy = np.zeros_like(self._y)
        elif moon.pattern == "shear_y":
            ux = np.zeros_like(self._x)
            uy = a * x_norm
        elif moon.pattern == "gyre":
            # Counterclockwise: u = (-y, x) scaled
            ux = -a * yc
            uy = a * xc
        else:
            raise ValueError(f"Unknown pattern: {moon.pattern}")
        return ux, uy

    def velocity_grid(self, t: float) -> Tuple[np.ndarray, np.ndarray]:
        """Return (ux, uy) arrays of shape (ny, nx) at time t."""
        ux = np.zeros_like(self._x)
        uy = np.zeros_like(self._y)
        for moon, (bx, by) in zip(self.moons, self._basis):
            s = np.sin(moon.omega * t + moon.phase)
            ux = ux + bx * s
            uy = uy + by * s
        return ux, uy

    def velocity_at(
        self, x: float, y: float, t: float
    ) -> Tuple[float, float]:
        """Bilinear-sample tide velocity at a point (clamped to domain)."""
        ux, uy = self.velocity_grid(t)
        return (
            float(self._sample(ux, x, y)),
            float(self._sample(uy, x, y)),
        )

    def _sample(self, field: np.ndarray, x: float, y: float) -> float:
        d = self.domain
        # Normalized indices into the grid
        fx = (x - d.x_min) / d.dx if d.dx > 0 else 0.0
        fy = (y - d.y_min) / d.dy if d.dy > 0 else 0.0
        fx = float(np.clip(fx, 0.0, d.nx - 1.000001))
        fy = float(np.clip(fy, 0.0, d.ny - 1.000001))
        i0 = int(np.floor(fx))
        j0 = int(np.floor(fy))
        i1 = min(i0 + 1, d.nx - 1)
        j1 = min(j0 + 1, d.ny - 1)
        tx = fx - i0
        ty = fy - j0
        v00 = field[j0, i0]
        v10 = field[j0, i1]
        v01 = field[j1, i0]
        v11 = field[j1, i1]
        return (
            (1 - tx) * (1 - ty) * v00
            + tx * (1 - ty) * v10
            + (1 - tx) * ty * v01
            + tx * ty * v11
        )

    def component_sin(self, moon_index: int, t: float) -> float:
        """Scalar sin(ωt+φ) for regression / tide-table checks."""
        moon = self.moons[moon_index]
        return float(np.sin(moon.omega * t + moon.phase))
