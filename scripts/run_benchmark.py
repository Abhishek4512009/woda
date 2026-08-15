#!/usr/bin/env python3
"""Run a WODA performance snapshot (time-to-ε leaderboard).

Use after SwarmOpt changes to compare controllers on fixed worlds/seeds:

  ./scripts/run_benchmark.py
  ./scripts/run_benchmark.py --t-max 30 --seeds 0,1,2
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from woda.benchmark.leaderboard import write_leaderboard_artifacts
from woda.benchmark.suite import default_controllers, run_suite, save_snapshot
from woda.swarm.adapter import swarmopt_available


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="WODA benchmark snapshot")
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
        help="Episode horizon override (seconds); default 40 for quick snaps",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=root / "artifacts" / "metrics",
        help="Directory for snapshot JSON",
    )
    parser.add_argument(
        "--controllers",
        default=None,
        help="Comma-separated controller names (default: all available)",
    )
    args = parser.parse_args()

    world_paths = [
        root / "configs" / "worlds" / f"{name.strip()}.yaml"
        for name in args.worlds.split(",")
        if name.strip()
    ]
    seeds = [int(s) for s in args.seeds.split(",") if s.strip()]

    available = default_controllers()
    if args.controllers:
        wanted = [c.strip() for c in args.controllers.split(",") if c.strip()]
        missing = [c for c in wanted if c not in available]
        if missing:
            raise SystemExit(
                f"Unknown controllers {missing}; available: {sorted(available)}"
            )
        controllers = {k: available[k] for k in wanted}
    else:
        controllers = available

    print(f"swarmopt:    {'yes' if swarmopt_available() else 'no (seek_penny only)'}")
    print(f"worlds:      {[p.stem for p in world_paths]}")
    print(f"controllers: {list(controllers)}")
    print(f"seeds:       {seeds}")
    print(f"t_max:       {args.t_max}s")
    print("Running…")

    summary = run_suite(
        world_paths,
        controllers=controllers,
        seeds=seeds,
        t_max=args.t_max,
    )
    path = save_snapshot(summary, args.out_dir)
    board_paths = write_leaderboard_artifacts(summary, args.out_dir)

    print(f"\nWrote {path}")
    print(f"Also   {args.out_dir / 'latest.json'}")
    print(f"Board  {board_paths['markdown']}")
    print("\nLeaderboard (median time-to-ε, lower is better):")
    for row in summary.leaderboard():
        tte = row["median_time_to_eps"]
        tte_s = f"{tte:.2f}s" if tte is not None else "fail"
        print(
            f"  {row['world']:14} {row['controller']:18} "
            f"success={row['success_rate']:.0%}  "
            f"median_tτε={tte_s:8}  "
            f"mean_best={row['mean_final_best_distance']:.2f}m"
        )
    print("\nPrimary metric: median time-to-ε across seeds (see docs/benchmark-protocol.md).")
    print(f"Ranked SwarmOpt table: {board_paths['markdown']}")


if __name__ == "__main__":
    main()
