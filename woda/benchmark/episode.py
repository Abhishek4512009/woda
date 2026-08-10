"""Headless episode runner: ocean + fleet + controller → EpisodeResult."""

from __future__ import annotations

import time
from typing import Callable, Optional

import numpy as np

from woda.agents.fleet import Fleet
from woda.benchmark.metrics import EpisodeResult
from woda.ocean.simulator import OceanSimulator
from woda.world.config import WorldConfig

# factory(fleet, config) -> callable(fleet, penny) -> controls
ControllerFactory = Callable


def run_episode(
    config: WorldConfig,
    controller_factory: ControllerFactory,
    *,
    controller_name: str = "custom",
    seed: Optional[int] = None,
    t_max: Optional[float] = None,
) -> EpisodeResult:
    """Run one episode until t_max; record time-to-ε and secondary metrics."""
    seed = config.episode.seed if seed is None else int(seed)
    t_max = config.episode.t_max if t_max is None else float(t_max)
    eps = config.episode.epsilon
    dt = config.episode.dt

    sim = OceanSimulator(config)
    sim._rng = np.random.default_rng(seed)
    sim.reset()
    rng = np.random.default_rng(seed + 17)
    fleet = Fleet.spawn(config.agents, config.domain, rng=rng)
    controller = controller_factory(fleet, config)

    t_eps: Optional[float] = None
    total_violations = 0
    steps = 0
    t0 = time.perf_counter()

    while sim.t < t_max - 0.5 * dt:
        controls = controller(fleet, sim.penny)
        fleet.set_controls(controls)
        total_violations += fleet.step(dt, sim.t, sim.tide, sim.viscosity)
        sim.step(dt)
        steps += 1

        if sim.penny.active and len(fleet.suits):
            dists = np.linalg.norm(
                fleet.positions - np.array([sim.penny.x, sim.penny.y]), axis=1
            )
            best = float(dists.min())
            if t_eps is None and best < eps:
                t_eps = float(sim.t)

    wall = time.perf_counter() - t0
    positions = fleet.positions
    if sim.penny.active and len(positions):
        dists = np.linalg.norm(
            positions - np.array([sim.penny.x, sim.penny.y]), axis=1
        )
        final_best = float(dists.min())
        final_mean = float(dists.mean())
    else:
        final_best = float("inf")
        final_mean = float("inf")

    return EpisodeResult(
        world=config.name,
        controller=controller_name,
        seed=seed,
        success=t_eps is not None,
        time_to_eps=t_eps,
        final_best_distance=final_best,
        final_mean_distance=final_mean,
        total_violations=total_violations,
        t_max=t_max,
        epsilon=eps,
        n_agents=config.agents.n,
        steps=steps,
        wall_time_sec=wall,
    )
