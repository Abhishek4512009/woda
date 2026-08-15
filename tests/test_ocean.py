"""Ocean viscosity map and penny advection."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from woda.ocean.simulator import OceanSimulator
from woda.ocean.viscosity import ViscosityMap
from woda.world.config import Domain, LiquidZone, load_world_config, world_config_from_dict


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


def test_penny_advects_with_uniform_tide(worlds_dir: Path):
    """Forward-Euler penny track matches ∫₀^{1/2} 2 sin(πt) dt = 2/π."""
    cfg = load_world_config(worlds_dir / "analytic_uniform.yaml")
    expected_x = 5.0 + 2.0 / np.pi

    sim = OceanSimulator(cfg)
    _, xs, ys = sim.run_penny_track(t_max=0.5)
    assert ys[-1] == pytest.approx(5.0, abs=1e-6)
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


def test_spring_tide_penny_track_finite(worlds_dir: Path):
    cfg = load_world_config(worlds_dir / "spring_tide.yaml")
    sim = OceanSimulator(cfg)
    assert sim.viscosity.at(30.0, 50.0) == pytest.approx(5.0e-4)
    times, xs, ys = sim.run_penny_track(t_max=5.0)
    assert len(times) > 10
    assert np.isfinite(xs).all() and np.isfinite(ys).all()


def test_calm_one_moon_penny_track_stays_finite(worlds_dir: Path):
    cfg = load_world_config(worlds_dir / "calm_one_moon.yaml")
    sim = OceanSimulator(cfg)
    times, xs, ys = sim.run_penny_track(t_max=10.0)
    assert len(times) > 1
    assert np.isfinite(xs).all()
    assert np.isfinite(ys).all()
