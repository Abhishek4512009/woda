"""Benchmark suite: worlds × controllers × seeds → snapshot JSON."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Dict, Optional, Sequence, Union

from woda.agents.controllers import seek_penny_controls
from woda.benchmark.episode import run_episode
from woda.benchmark.metrics import SuiteSummary
from woda.swarm.adapter import make_swarmopt_controller, swarmopt_available
from woda.world.config import load_world_config

PathLike = Union[str, Path]


def _seek_factory(gain: float = 1.0) -> Callable:
    def factory(fleet, config):
        def ctrl(fleet, penny):
            return seek_penny_controls(fleet, penny, gain=gain)

        return ctrl

    return factory


def _swarmopt_factory(algo: str) -> Callable:
    def factory(fleet, config):
        return make_swarmopt_controller(fleet, config.domain, algo=algo)

    return factory


def default_controllers() -> Dict[str, Callable]:
    """Built-in controller factories for regression snapshots."""
    ctrls: Dict[str, Callable] = {
        "seek_penny": _seek_factory(1.0),
    }
    if swarmopt_available():
        for algo in ("global", "local", "unified"):
            ctrls[f"swarmopt_{algo}"] = _swarmopt_factory(algo)
    return ctrls


def swarmopt_controllers() -> Dict[str, Callable]:
    """SwarmOpt-only factories (empty if SwarmOpt is not installed)."""
    return {
        k: v
        for k, v in default_controllers().items()
        if k.startswith("swarmopt_")
    }


def run_suite(
    worlds: Sequence[PathLike],
    *,
    controllers: Optional[Dict[str, Callable]] = None,
    seeds: Sequence[int] = (0, 1, 2),
    t_max: Optional[float] = None,
    snapshot_id: Optional[str] = None,
) -> SuiteSummary:
    controllers = controllers or default_controllers()
    now = datetime.now(timezone.utc)
    sid = snapshot_id or now.strftime("%Y%m%dT%H%M%SZ")
    summary = SuiteSummary(
        snapshot_id=sid,
        created_at=now.isoformat(),
        swarmopt_available=swarmopt_available(),
    )

    for world_path in worlds:
        cfg = load_world_config(world_path)
        for name, factory in controllers.items():
            for seed in seeds:
                result = run_episode(
                    cfg,
                    factory,
                    controller_name=name,
                    seed=seed,
                    t_max=t_max,
                )
                summary.results.append(result)
    return summary


def save_snapshot(summary: SuiteSummary, out_dir: PathLike) -> Path:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"snapshot_{summary.snapshot_id}.json"
    path.write_text(json.dumps(summary.to_dict(), indent=2), encoding="utf-8")
    latest = out / "latest.json"
    latest.write_text(path.read_text(encoding="utf-8"), encoding="utf-8")
    return path
