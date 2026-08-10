#!/usr/bin/env python3
"""Realtime WODA viewer — ocean, penny, and seek-penny suits.

Simulation stays headless; this is a local render client. A future VR /
App Store game would consume the same episode state through a different client.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

from woda.agents.controllers import seek_penny_controls
from woda.agents.fleet import Fleet
from woda.ocean.simulator import OceanSimulator
from woda.viz import RealtimeEpisode, run_realtime_viewer
from woda.world.config import load_world_config


def default_world_path() -> Path:
    return Path(__file__).resolve().parents[1] / "configs" / "worlds" / "spring_tide.yaml"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run WODA in realtime (matplotlib viewer)"
    )
    parser.add_argument(
        "--world",
        type=Path,
        default=default_world_path(),
        help="World YAML (default: spring_tide)",
    )
    parser.add_argument(
        "--realtime",
        type=float,
        default=2.0,
        help="Playback speed vs wall clock (2 = twice as fast as sim time)",
    )
    parser.add_argument(
        "--gain",
        type=float,
        default=1.0,
        help="Seek-penny control gain (intent magnitude before max_swim cap)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Override episode seed for suit spawn",
    )
    args = parser.parse_args()

    cfg = load_world_config(args.world)
    sim = OceanSimulator(cfg)
    seed = args.seed if args.seed is not None else cfg.episode.seed
    rng = np.random.default_rng(seed)
    fleet = Fleet.spawn(cfg.agents, cfg.domain, rng=rng)

    def controller(fleet, penny):
        return seek_penny_controls(fleet, penny, gain=args.gain)

    episode = RealtimeEpisode(sim=sim, fleet=fleet, controller=controller)

    print(f"world:     {cfg.name}")
    print(f"suits:     {cfg.agents.n}  d_min={cfg.agents.d_min}  boundaries={cfg.agents.boundaries}")
    print(f"dt:        {cfg.episode.dt}  t_max={cfg.episode.t_max}")
    print(f"realtime:  {args.realtime}×")
    print("controls:  space=pause  q=quit")
    print("Opening viewer window…")

    run_realtime_viewer(episode, realtime_factor=args.realtime)


if __name__ == "__main__":
    main()
