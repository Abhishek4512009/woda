#!/usr/bin/env python3
"""Run a SwarmOpt leaderboard on WODA worlds and write ranked tables.

  python scripts/run_leaderboard.py
  python scripts/run_leaderboard.py --t-max 40 --seeds 0,1,2 --include-baseline
"""

from __future__ import annotations

import argparse
from pathlib import Path

from woda.benchmark.leaderboard import write_leaderboard_artifacts
from woda.benchmark.suite import (
    default_controllers,
    run_suite,
    save_snapshot,
    swarmopt_controllers,
)
from woda.swarm.adapter import swarmopt_available


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(
        description="WODA × SwarmOpt ranked leaderboard"
    )
    parser.add_argument(
        "--worlds",
        default="calm,spring_tide",
        help="Comma-separated world names under configs/worlds/",
    )
    parser.add_argument(
        "--seeds",
        default="0,1,2",
        help="Comma-separated integer seeds",
    )
    parser.add_argument(
        "--t-max",
        type=float,
        default=40.0,
        help="Episode horizon (seconds)",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=root / "artifacts" / "metrics",
        help="Output directory for snapshot + leaderboard files",
    )
    parser.add_argument(
        "--include-baseline",
        action="store_true",
        help="Also run seek_penny greedy baseline for comparison",
    )
    parser.add_argument(
        "--algos",
        default="global,local,unified",
        help="Comma-separated SwarmOpt algo names (mapped to swarmopt_<name>)",
    )
    args = parser.parse_args()

    if not swarmopt_available():
        raise SystemExit(
            "swarmopt is not installed. From the woda venv run:\n"
            "  pip install -e ../swarmopt"
        )

    world_paths = [
        root / "configs" / "worlds" / f"{name.strip()}.yaml"
        for name in args.worlds.split(",")
        if name.strip()
    ]
    seeds = [int(s) for s in args.seeds.split(",") if s.strip()]

    available = default_controllers()
    controllers = {}
    for algo in args.algos.split(","):
        algo = algo.strip()
        if not algo:
            continue
        key = f"swarmopt_{algo}"
        if key not in available:
            raise SystemExit(
                f"Unknown controller {key!r}; available: {sorted(available)}"
            )
        controllers[key] = available[key]

    if args.include_baseline and "seek_penny" in available:
        controllers = {"seek_penny": available["seek_penny"], **controllers}

    print(f"worlds:      {[p.stem for p in world_paths]}")
    print(f"controllers: {list(controllers)}")
    print(f"seeds:       {seeds}")
    print(f"t_max:       {args.t_max}s")
    print("Running SwarmOpt leaderboard…")

    summary = run_suite(
        world_paths,
        controllers=controllers,
        seeds=seeds,
        t_max=args.t_max,
    )
    snap = save_snapshot(summary, args.out_dir)
    paths = write_leaderboard_artifacts(
        summary, args.out_dir, include_baseline=True
    )

    print(f"\nSnapshot:    {snap}")
    print(f"Leaderboard: {paths['markdown']}")
    print(f"CSV:         {paths['csv']}")
    print()
    print(paths["markdown"].read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
