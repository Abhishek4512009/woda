"""Phase 0–1 tests: config loading, analytic tides, viscosity, penny track."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from woda.ocean.simulator import OceanSimulator
from woda.ocean.viscosity import ViscosityMap
from woda.world.config import (
    Domain,
    LiquidZone,
    Moon,
    WorldConfig,
    load_world_config,
    world_config_from_dict,
)
from woda.world.tide import TideField

ROOT = Path(__file__).resolve().parents[1]
WORLDS = ROOT / "configs" / "worlds"


def test_load_calm_world():
    cfg = load_world_config(WORLDS / "calm.yaml")
    assert cfg.name == "calm"
    assert len(cfg.moons) == 8
    assert cfg.domain.nx == 65


def test_analytic_uniform_velocity():
    """u = A * sin(ωt) * (1, 0) with A=2, P=2 → ω=π."""
    cfg = load_world_config(WORLDS / "analytic_uniform.yaml")
    tide = TideField(cfg.domain, cfg.moons)

    for t in (0.0, 0.25, 0.5, 1.0):
        expected = 2.0 * np.sin(np.pi * t)
        ux, uy = tide.velocity_at(5.0, 5.0, t)
        assert uy == pytest.approx(0.0, abs=1e-12)
        assert ux == pytest.approx(expected, rel=1e-9, abs=1e-12)
        assert tide.component_sin(0, t) == pytest.approx(np.sin(np.pi * t))


def test_tide_table_spot_checks():
    """Reference sin(ωt+φ) values for regression (seeded calm moon 0)."""
    cfg = load_world_config(WORLDS / "calm.yaml")
    tide = TideField(cfg.domain, cfg.moons)
    moon = cfg.moons[0]
    # Hand-computed: sin(2π/50 * 12.5 + 0) = sin(π/2) = 1
    assert tide.component_sin(0, 12.5) == pytest.approx(1.0, abs=1e-12)
    # At t = P/4 relative to phase offset for moon 1 (φ=0.4)
    t = moon.period / 4.0
    assert tide.component_sin(0, t) == pytest.approx(
        np.sin(moon.omega * t + moon.phase), abs=1e-12
    )


def test_viscosity_zones_overwrite():
    domain = Domain(0, 10, 0, 10, nx=11, ny=11)
    zones = (
        LiquidZone("a", nu=1e-3, x_min=0, x_max=5, y_min=0, y_max=10),
        LiquidZone("b", nu=2e-3, x_min=2, x_max=4, y_min=2, y_max=4),
    )
    vmap = ViscosityMap(domain, base_nu=1e-6, zones=zones)
    assert vmap.at(1.0, 1.0) == pytest.approx(1e-3)
    assert vmap.at(3.0, 3.0) == pytest.approx(2e-3)
    assert vmap.at(9.0, 9.0) == pytest.approx(1e-6)


def test_penny_advects_with_uniform_tide():
    """Forward-Euler penny track matches ∫₀^{1/2} 2 sin(πt) dt = 2/π."""
    cfg = load_world_config(WORLDS / "analytic_uniform.yaml")
    expected_x = 5.0 + 2.0 / np.pi

    sim = OceanSimulator(cfg)
    _, xs, ys = sim.run_penny_track(t_max=0.5)
    assert ys[-1] == pytest.approx(5.0, abs=1e-6)
    # dt=0.01 left-Euler is within a few percent of the integral
    assert xs[-1] == pytest.approx(expected_x, rel=0.03, abs=0.05)

    fine = world_config_from_dict(
        {
            "name": "analytic_fine",
            "base_nu": 1e-6,
            "domain": {
                "x_min": 0,
                "x_max": 10,
                "y_min": 0,
                "y_max": 10,
                "nx": 11,
                "ny": 11,
            },
            "moons": [
                {
                    "name": "sole",
                    "period": 2.0,
                    "phase": 0.0,
                    "amplitude": 2.0,
                    "pattern": "uniform",
                    "ux": 1.0,
                    "uy": 0.0,
                }
            ],
            "penny": {"x": 5.0, "y": 5.0},
            "episode": {"dt": 0.001, "t_max": 0.5, "seed": 0},
        }
    )
    _, xs_f, ys_f = OceanSimulator(fine).run_penny_track(t_max=0.5)
    assert ys_f[-1] == pytest.approx(5.0, abs=1e-6)
    assert xs_f[-1] == pytest.approx(expected_x, rel=0.005, abs=0.01)


def test_world_rejects_empty_moons():
    with pytest.raises(ValueError):
        WorldConfig(
            name="bad",
            domain=Domain(),
            moons=(),
            base_nu=1e-6,
        )


def test_world_from_dict_roundtrip_keys():
    data = {
        "name": "mini",
        "base_nu": 1e-6,
        "domain": {
            "x_min": 0,
            "x_max": 1,
            "y_min": 0,
            "y_max": 1,
            "nx": 3,
            "ny": 3,
        },
        "moons": [
            {
                "name": "m",
                "period": 10.0,
                "amplitude": 0.1,
                "pattern": "uniform",
            }
        ],
        "penny": {"x": 0.5, "y": 0.5},
    }
    cfg = world_config_from_dict(data)
    assert cfg.moons[0].omega == pytest.approx(2 * np.pi / 10.0)


def test_spring_tide_loads():
    cfg = load_world_config(WORLDS / "spring_tide.yaml")
    sim = OceanSimulator(cfg)
    assert len(cfg.zones) == 3
    assert sim.viscosity.at(30.0, 50.0) == pytest.approx(5.0e-4)
    times, xs, ys = sim.run_penny_track(t_max=5.0)
    assert len(times) > 10
    assert np.isfinite(xs).all() and np.isfinite(ys).all()
