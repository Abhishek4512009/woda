"""Static kinematic-viscosity map from base ν plus rectangular zones."""

from __future__ import annotations

from typing import Sequence, Tuple

import numpy as np

from woda.world.config import Domain, LiquidZone


class ViscosityMap:
    """ν(x, y) on the domain grid. Later zones overwrite earlier ones."""

    def __init__(
        self,
        domain: Domain,
        base_nu: float,
        zones: Sequence[LiquidZone] = (),
    ):
        self.domain = domain
        self.base_nu = float(base_nu)
        self.zones = tuple(zones)
        self._grid = self._build(domain, self.base_nu, self.zones)

    @staticmethod
    def _build(
        domain: Domain, base_nu: float, zones: Sequence[LiquidZone]
    ) -> np.ndarray:
        nu = np.full((domain.ny, domain.nx), base_nu, dtype=float)
        xs = np.linspace(domain.x_min, domain.x_max, domain.nx)
        ys = np.linspace(domain.y_min, domain.y_max, domain.ny)
        xx, yy = np.meshgrid(xs, ys, indexing="xy")
        for zone in zones:
            mask = (
                (xx >= zone.x_min)
                & (xx <= zone.x_max)
                & (yy >= zone.y_min)
                & (yy <= zone.y_max)
            )
            nu[mask] = zone.nu
        return nu

    @property
    def grid(self) -> np.ndarray:
        return self._grid

    def at(self, x: float, y: float) -> float:
        """Nearest-cell viscosity (adequate for Phase 1 zone maps)."""
        d = self.domain
        i = int(np.clip(round((x - d.x_min) / d.dx), 0, d.nx - 1))
        j = int(np.clip(round((y - d.y_min) / d.dy), 0, d.ny - 1))
        return float(self._grid[j, i])

    def stats(self) -> Tuple[float, float, float]:
        """Return (min, mean, max) of the viscosity field."""
        return (
            float(self._grid.min()),
            float(self._grid.mean()),
            float(self._grid.max()),
        )
