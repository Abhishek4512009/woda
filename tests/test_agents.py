"""Agent suits: swim drag, boundaries, separation, fleet."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from woda.agents.boundaries import apply_boundary
from woda.agents.fleet import Fleet
from woda.agents.separation import soft_separate
from woda.agents.swimmer import Suit, swim_scale
from woda.ocean.simulator import OceanSimulator
from woda.ocean.viscosity import ViscosityMap
from woda.world.config import Domain, LiquidZone, Moon, load_world_config
from woda.world.tide import TideField


def test_swim_scale_syrup_vs_open():
    nu_ref = 1e-6
    assert swim_scale(0.0, nu_ref) == pytest.approx(1.0)
    assert swim_scale(nu_ref, nu_ref) == pytest.approx(0.5)
    assert swim_scale(1e-3, nu_ref) < 0.01


def test_suit_advects_with_tide_zero_control(worlds_dir: Path):
    """With u_ctrl=0, suit matches tide advection like the penny."""
    cfg = load_world_config(worlds_dir / "analytic_uniform.yaml")
    sim = OceanSimulator(cfg)
    suit = Suit(x=5.0, y=5.0, u_ctrl=(0.0, 0.0), max_swim=1.0)
    dt = cfg.episode.dt
    while sim.t < 0.5 - 0.5 * dt:
        suit.step(
            dt=dt,
            t=sim.t,
            tide=sim.tide,
            viscosity=sim.viscosity,
            domain=cfg.domain,
            nu_ref=1e-6,
            boundaries="clamp",
        )
        sim.step(dt)
        sim.history.clear()
    expected_x = 5.0 + 2.0 / np.pi
    assert suit.y == pytest.approx(5.0, abs=1e-6)
    assert suit.x == pytest.approx(expected_x, rel=0.03, abs=0.05)


def test_high_viscosity_reduces_swim_progress():
    domain = Domain(0, 10, 0, 10, nx=11, ny=11)
    moon = Moon(name="still", period=1e9, amplitude=0.0, pattern="uniform")
    tide = TideField(domain, [moon])
    open_map = ViscosityMap(domain, base_nu=1e-6)
    syrup_map = ViscosityMap(
        domain,
        base_nu=1e-6,
        zones=(LiquidZone("syrup", nu=1e-3, x_min=0, x_max=10, y_min=0, y_max=10),),
    )
    open_suit = Suit(x=5.0, y=5.0, max_swim=2.0)
    syrup_suit = Suit(x=5.0, y=5.0, max_swim=2.0)
    open_suit.set_control(1.0, 0.0)
    syrup_suit.set_control(1.0, 0.0)
    for _ in range(20):
        open_suit.step(0.1, 0.0, tide, open_map, domain, nu_ref=1e-6)
        syrup_suit.step(0.1, 0.0, tide, syrup_map, domain, nu_ref=1e-6)
    assert open_suit.x > syrup_suit.x + 0.5


def test_soft_separate_pushes_apart():
    pts, violations = soft_separate([(0.0, 0.0), (0.1, 0.0)], d_min=1.0)
    assert violations >= 1
    dist = np.hypot(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1])
    assert dist == pytest.approx(1.0, abs=1e-9)


def test_soft_separate_noop_when_far():
    pts, violations = soft_separate([(0.0, 0.0), (5.0, 0.0)], d_min=1.0)
    assert violations == 0
    assert pts[0] == (0.0, 0.0) and pts[1] == (5.0, 0.0)


def test_boundary_clamp_wrap_no_flux():
    domain = Domain(0, 10, 0, 10, nx=11, ny=11)
    assert apply_boundary(-1.0, 5.0, domain, "clamp") == (0.0, 5.0)
    assert apply_boundary(11.0, 5.0, domain, "wrap")[0] == pytest.approx(1.0)
    x, y = apply_boundary(11.0, 5.0, domain, "no_flux", prev_x=9.0, prev_y=5.0)
    assert x == pytest.approx(9.0)
    assert y == pytest.approx(5.0)


def test_fleet_enforces_d_min(worlds_dir: Path):
    cfg = load_world_config(worlds_dir / "calm.yaml")
    sim = OceanSimulator(cfg)
    fleet = Fleet.spawn(
        cfg.agents,
        cfg.domain,
        positions=[(50.0, 50.0), (50.2, 50.0)]
        + [(10.0 + i, 10.0) for i in range(cfg.agents.n - 2)],
        rng=np.random.default_rng(0),
    )
    fleet.set_controls([(0.0, 0.0)] * cfg.agents.n)
    fleet.step(cfg.episode.dt, sim.t, sim.tide, sim.viscosity)
    d = np.linalg.norm(fleet.positions[0] - fleet.positions[1])
    assert d >= cfg.agents.d_min - 1e-6


def test_seek_penny_controls_point_toward_target(worlds_dir: Path):
    from woda.agents.controllers import seek_penny_controls
    from woda.ocean.simulator import PennyState
    from woda.viz.realtime import RealtimeEpisode

    cfg = load_world_config(worlds_dir / "calm.yaml")
    sim = OceanSimulator(cfg)
    fleet = Fleet.spawn(
        cfg.agents,
        cfg.domain,
        positions=[(0.0, 0.0)] + [(5.0 + i, 5.0) for i in range(cfg.agents.n - 1)],
        rng=np.random.default_rng(1),
    )
    penny = PennyState(x=10.0, y=0.0, active=True)
    ctrls = seek_penny_controls(fleet, penny, gain=1.0)
    assert ctrls[0][0] == pytest.approx(1.0)
    assert ctrls[0][1] == pytest.approx(0.0)

    episode = RealtimeEpisode(sim=sim, fleet=fleet)
    state = episode.step()
    assert state.t > 0
    assert state.suit_xy.shape == (cfg.agents.n, 2)
