#!/usr/bin/env python3
"""Run a sample ocean world: advect the penny and write snapshot figures."""

from __future__ import annotations

import argparse
from pathlib import Path

from woda.ocean.simulator import OceanSimulator
from woda.ocean.viz import plot_ocean_frame, plot_penny_track
from woda.world.config import load_world_config


def default_world_path() -> Path:
    root = Path(__file__).resolve().parents[1]
    return root / "configs" / "worlds" / "calm.yaml"


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a WODA ocean world sample")
    parser.add_argument(
        "--world",
        type=Path,
        default=default_world_path(),
        help="Path to world YAML/JSON config",
    )
    parser.add_argument(
        "--t-max",
        type=float,
        default=None,
        help="Override episode t_max (seconds)",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path("artifacts"),
        help="Directory for PNG outputs",
    )
    parser.add_argument(
        "--no-plot",
        action="store_true",
        help="Skip matplotlib figures",
    )
    args = parser.parse_args()

    cfg = load_world_config(args.world)
    sim = OceanSimulator(cfg)
    t_max = args.t_max if args.t_max is not None else cfg.episode.t_max

    times, xs, ys = sim.run_penny_track(t_max=t_max)
    nu_min, nu_mean, nu_max = sim.viscosity.stats()
    ux, uy = sim.tide.velocity_grid(times[-1])
    speed = (ux**2 + uy**2) ** 0.5

    print(f"world:        {cfg.name}")
    print(f"moons:        {len(cfg.moons)}")
    print(f"t_max:        {t_max:.2f} s  (dt={cfg.episode.dt})")
    print(f"ν range:      [{nu_min:.3e}, {nu_max:.3e}]  mean={nu_mean:.3e}")
    print(f"penny start:  ({xs[0]:.3f}, {ys[0]:.3f})")
    print(f"penny end:    ({xs[-1]:.3f}, {ys[-1]:.3f})")
    print(f"|u| @ end:    min={speed.min():.4f}  max={speed.max():.4f} m/s")

    if not args.no_plot:
        args.out_dir.mkdir(parents=True, exist_ok=True)
        frame_path = args.out_dir / f"{cfg.name}_frame.png"
        track_path = args.out_dir / f"{cfg.name}_track.png"
        # Restore penny to end state for frame plot
        sim.penny.x, sim.penny.y = float(xs[-1]), float(ys[-1])
        sim.penny.active = True
        sim.t = float(times[-1])
        plot_ocean_frame(sim, t=sim.t, out_path=frame_path)
        plot_penny_track(times, xs, ys, sim, out_path=track_path)
        print(f"wrote:        {frame_path}")
        print(f"wrote:        {track_path}")


if __name__ == "__main__":
    main()
