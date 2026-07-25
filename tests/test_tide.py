"""Tide field analytic checks and regression spot-checks."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from woda.world.config import load_world_config
from woda.world.tide import TideField


def test_analytic_uniform_velocity(worlds_dir: Path):
    """u = A * sin(ωt) * (1, 0) with A=2, P=2 → ω=π."""
    cfg = load_world_config(worlds_dir / "analytic_uniform.yaml")
    tide = TideField(cfg.domain, cfg.moons)

    for t in (0.0, 0.25, 0.5, 1.0):
        expected = 2.0 * np.sin(np.pi * t)
        ux, uy = tide.velocity_at(5.0, 5.0, t)
        assert uy == pytest.approx(0.0, abs=1e-12)
        assert ux == pytest.approx(expected, rel=1e-9, abs=1e-12)
        assert tide.component_sin(0, t) == pytest.approx(np.sin(np.pi * t))


def test_tide_table_spot_checks(worlds_dir: Path):
    """Reference sin(ωt+φ) values for regression (calm moon 0)."""
    cfg = load_world_config(worlds_dir / "calm.yaml")
    tide = TideField(cfg.domain, cfg.moons)
    moon = cfg.moons[0]
    # Hand-computed: sin(2π/50 * 12.5 + 0) = sin(π/2) = 1
    assert tide.component_sin(0, 12.5) == pytest.approx(1.0, abs=1e-12)
    t = moon.period / 4.0
    assert tide.component_sin(0, t) == pytest.approx(
        np.sin(moon.omega * t + moon.phase), abs=1e-12
    )
