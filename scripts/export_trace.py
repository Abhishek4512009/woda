#!/usr/bin/env python3
"""Run one seek_penny episode and write its trace as a SwarmOpt-style CSV."""

from __future__ import annotations

import argparse
from pathlib import Path

from woda.agents.fleet import Fleet
from woda.agents.controllers import seek_penny_controls
from woda.benchmark.trace import trace_episode, write_episode_csv
from woda.world.config import load_world_config


def default_world_path() -> Path:
    root = Path(__file__).resolve().parents[1]
    return root / "configs" / "worlds" / "calm.yaml"


def seek_penny_factory(fleet: Fleet, config):
    def controller(fleet_, penny):
        return seek_penny_controls(fleet_, penny)

    return controller


def main() -> None:
    parser = argparse.ArgumentParser(description="Export one episode trace as CSV")
    parser.add_argument(
        "--world",
        type=Path,
        default=default_world_path(),
        help="Path to world YAML/JSON config",
    )
    parser.add_argument("--seed", type=int, default=None, help="Random seed")
    parser.add_argument("--t-max", type=float, default=None, help="Episode horizon (s)")
    parser.add_argument(
        "--every",
        type=int,
        default=1,
        help="Record every Nth step (default: every step)",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Output CSV path (default: artifacts/traces/<world>_<controller>_<seed>.csv)",
    )
    args = parser.parse_args()

    config = load_world_config(args.world)
    seed = config.episode.seed if args.seed is None else int(args.seed)
    rows = trace_episode(
        config,
        seek_penny_factory,
        controller_name="seek_penny",
        seed=args.seed,
        t_max=args.t_max,
        every=args.every,
    )
    out = args.out or (
        Path("artifacts") / "traces" / f"{config.name}_seek_penny_{seed}.csv"
    )
    write_episode_csv(out, rows)
    print(f"wrote {len(rows)} rows -> {out}")


if __name__ == "__main__":
    main()
