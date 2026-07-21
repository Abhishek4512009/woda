"""Ocean episode: advance tide field and advect the penny tracer."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Tuple

import numpy as np

from woda.ocean.viscosity import ViscosityMap
from woda.world.config import WorldConfig
from woda.world.tide import TideField


@dataclass
class PennyState:
    x: float
    y: float
    active: bool = False


@dataclass
class OceanSnapshot:
    t: float
    penny: PennyState
    ux: np.ndarray
    uy: np.ndarray


@dataclass
class OceanSimulator:
    """Kinematic ocean: tide velocity + viscosity map + penny advection.

    Agents / SwarmOpt arrive in Phase 2–3. Phase 1 only moves the penny
    with the tide (optional isotropic diffusion).
    """

    config: WorldConfig
    tide: TideField = field(init=False)
    viscosity: ViscosityMap = field(init=False)
    t: float = field(init=False, default=0.0)
    penny: PennyState = field(init=False)
    _rng: np.random.Generator = field(init=False, repr=False)
    history: List[OceanSnapshot] = field(default_factory=list, repr=False)

    def __post_init__(self) -> None:
        cfg = self.config
        self.tide = TideField(cfg.domain, cfg.moons)
        self.viscosity = ViscosityMap(cfg.domain, cfg.base_nu, cfg.zones)
        self._rng = np.random.default_rng(cfg.episode.seed)
        self.reset()

    def reset(self) -> None:
        self.t = 0.0
        p = self.config.penny
        self.penny = PennyState(x=p.x, y=p.y, active=False)
        self.history.clear()
        self._maybe_drop()

    def _maybe_drop(self) -> None:
        if not self.penny.active and self.t >= self.config.penny.t_drop:
            self.penny.active = True
            self.penny.x = self.config.penny.x
            self.penny.y = self.config.penny.y

    def _clamp_to_domain(self, x: float, y: float) -> Tuple[float, float]:
        d = self.config.domain
        return (
            float(np.clip(x, d.x_min, d.x_max)),
            float(np.clip(y, d.y_min, d.y_max)),
        )

    def step(self, dt: Optional[float] = None) -> OceanSnapshot:
        """Advance one timestep; return a snapshot of fields + penny.

        Forward Euler: sample velocity at the start of the interval, then
        advance position and clock.
        """
        if dt is None:
            dt = self.config.episode.dt
        self._maybe_drop()

        if self.penny.active:
            ux, uy = self.tide.velocity_at(self.penny.x, self.penny.y, self.t)
            nx = self.penny.x + ux * dt
            ny = self.penny.y + uy * dt
            diff = self.config.penny.diffusion
            if diff > 0:
                sigma = np.sqrt(2.0 * diff * dt)
                nx += float(self._rng.normal(0.0, sigma))
                ny += float(self._rng.normal(0.0, sigma))
            self.penny.x, self.penny.y = self._clamp_to_domain(nx, ny)

        self.t += dt
        ux_grid, uy_grid = self.tide.velocity_grid(self.t)
        snap = OceanSnapshot(
            t=self.t,
            penny=PennyState(
                x=self.penny.x, y=self.penny.y, active=self.penny.active
            ),
            ux=ux_grid,
            uy=uy_grid,
        )
        self.history.append(snap)
        return snap

    def run(self, t_max: Optional[float] = None) -> List[OceanSnapshot]:
        """Integrate until t_max, retaining velocity grids in history."""
        if t_max is None:
            t_max = self.config.episode.t_max
        dt = self.config.episode.dt
        self.reset()
        self.history.clear()
        while self.t < t_max - 0.5 * dt:
            self.step(dt)
        return self.history

    def run_penny_track(
        self, t_max: Optional[float] = None
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Lightweight track: arrays (t, x, y) without storing velocity grids."""
        if t_max is None:
            t_max = self.config.episode.t_max
        dt = self.config.episode.dt
        self.reset()
        times: List[float] = [self.t]
        xs: List[float] = [self.penny.x]
        ys: List[float] = [self.penny.y]
        while self.t < t_max - 0.5 * dt:
            self.step(dt)
            self.history.clear()
            times.append(self.t)
            xs.append(self.penny.x)
            ys.append(self.penny.y)
        return np.asarray(times), np.asarray(xs), np.asarray(ys)
