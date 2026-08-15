"""SwarmOpt-style CSV trace export for a single episode.

One row per simulated timestep; columns follow the SwarmOpt benchmark CSV
style so traces can be compared outside this repo.
"""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Dict, List, Optional, Sequence

import numpy as np

from woda.agents.fleet import Fleet
from woda.benchmark.episode import ControllerFactory
from woda.ocean.simulator import OceanSimulator
from woda.world.config import WorldConfig

#: Column order written to the CSV header and expected in each row dict.
CSV_COLUMNS = (
    "t",
    "best_distance",
    "mean_distance",
    "violations",
    "controller",
    "world",
    "seed",
)


def write_episode_csv(path, rows: Sequence[Dict[str, object]]) -> Path:
    """Write episode rows to ``path`` as CSV.

    Each row must provide every key in :data:`CSV_COLUMNS`. Parent
    directories are created as needed. Returns the written path.
    """
    path = Path(path)
    missing = [
        index
        for index, row in enumerate(rows)
        if any(key not in row for key in CSV_COLUMNS)
    ]
    if not rows or missing:
        raise ValueError(f"rows must all contain columns {list(CSV_COLUMNS)}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(CSV_COLUMNS))
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
    return path


def trace_episode(
    config: WorldConfig,
    controller_factory: ControllerFactory,
    *,
    controller_name: str = "custom",
    seed: Optional[int] = None,
    t_max: Optional[float] = None,
    every: int = 1,
) -> List[Dict[str, object]]:
    """Run one episode and return one row dict per recorded timestep.

    Mirrors :func:`woda.benchmark.episode.run_episode` but keeps per-step
    distance/violation statistics instead of only the summary ``EpisodeResult``.
    ``every`` records every Nth step (``every=1`` records all steps).
    """
    if every < 1:
        raise ValueError("every must be a positive integer")
    seed = config.episode.seed if seed is None else int(seed)
    t_max = config.episode.t_max if t_max is None else float(t_max)
    dt = config.episode.dt

    sim = OceanSimulator(config)
    sim._rng = np.random.default_rng(seed)
    sim.reset()
    rng = np.random.default_rng(seed + 17)
    fleet = Fleet.spawn(config.agents, config.domain, rng=rng)
    controller = controller_factory(fleet, config)

    rows: List[Dict[str, object]] = []
    step = 0
    while sim.t < t_max - 0.5 * dt:
        controls = controller(fleet, sim.penny)
        fleet.set_controls(controls)
        violations = int(fleet.step(dt, sim.t, sim.tide, sim.viscosity))
        sim.step(dt)
        step += 1

        if step % every != 0:
            continue

        if sim.penny.active and len(fleet.suits):
            dists = np.linalg.norm(
                fleet.positions - np.array([sim.penny.x, sim.penny.y]), axis=1
            )
            best = float(dists.min())
            mean = float(dists.mean())
        else:
            best = float("inf")
            mean = float("inf")

        rows.append(
            {
                "t": round(float(sim.t), 6),
                "best_distance": best,
                "mean_distance": mean,
                "violations": violations,
                "controller": controller_name,
                "world": config.name,
                "seed": seed,
            }
        )
    return rows
