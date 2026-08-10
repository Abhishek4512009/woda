"""Realtime visualization client for the headless ocean + suit sim.

The simulation core stays render-agnostic. This matplotlib viewer is one
client; a future VR / app-store game would be another client consuming the
same state stream.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, List, Optional, Sequence, Tuple

import numpy as np

from woda.agents.controllers import seek_penny_controls
from woda.agents.fleet import Fleet
from woda.ocean.simulator import OceanSimulator


@dataclass
class RealtimeState:
    """Snapshot a render client can draw."""

    t: float
    penny_xy: Tuple[float, float]
    penny_active: bool
    suit_xy: np.ndarray  # (n, 2)
    best_distance: float
    violations: int
    ux: np.ndarray
    uy: np.ndarray


@dataclass
class RealtimeEpisode:
    """Drive ocean + fleet in lockstep; optional controller supplies u_ctrl."""

    sim: OceanSimulator
    fleet: Fleet
    controller: Callable[[Fleet, object], Sequence[Tuple[float, float]]] = field(
        default=seek_penny_controls
    )
    paused: bool = False
    loop: bool = True
    trail: List[Tuple[float, float]] = field(default_factory=list)
    max_trail: int = 200
    _spawn_seed: int = field(default=0, repr=False)

    def __post_init__(self) -> None:
        self._spawn_seed = int(self.sim.config.episode.seed)

    def restart(self) -> None:
        """Reset ocean and respawn suits (same seed → reproducible layout)."""
        cfg = self.sim.config
        self.sim.reset()
        rng = np.random.default_rng(self._spawn_seed)
        self.fleet = Fleet.spawn(cfg.agents, cfg.domain, rng=rng)
        self.trail.clear()
        self.paused = False

    def step(self) -> RealtimeState:
        cfg = self.sim.config
        if not self.paused:
            # Loop demo when the episode clock ends (viewer default).
            if self.loop and self.sim.t >= cfg.episode.t_max - 0.5 * cfg.episode.dt:
                self.restart()

            controls = self.controller(self.fleet, self.sim.penny)
            self.fleet.set_controls(controls)
            self.fleet.step(
                cfg.episode.dt, self.sim.t, self.sim.tide, self.sim.viscosity
            )
            self.sim.step(cfg.episode.dt)
            if self.sim.penny.active:
                self.trail.append((self.sim.penny.x, self.sim.penny.y))
                if len(self.trail) > self.max_trail:
                    self.trail = self.trail[-self.max_trail :]

        ux, uy = self.sim.tide.velocity_grid(self.sim.t)
        positions = self.fleet.positions
        if self.sim.penny.active and len(positions):
            dists = np.linalg.norm(
                positions - np.array([self.sim.penny.x, self.sim.penny.y]), axis=1
            )
            best = float(dists.min())
        else:
            best = float("inf")
        return RealtimeState(
            t=self.sim.t,
            penny_xy=(self.sim.penny.x, self.sim.penny.y),
            penny_active=self.sim.penny.active,
            suit_xy=positions,
            best_distance=best,
            violations=self.fleet.last_violations,
            ux=ux,
            uy=uy,
        )


def run_realtime_viewer(
    episode: RealtimeEpisode,
    *,
    realtime_factor: float = 1.0,
    quiver_every: int = 5,
    title: Optional[str] = None,
) -> None:
    """Open an interactive window and animate (loops by default).

    Keys: p / space = pause, r = restart, q = quit.

    Uses an explicit event-loop tick instead of FuncAnimation so the sim
    keeps running on macOS when the window is focused (FuncAnimation timers
    can stall; key-repeat then looks like “only moves while holding space”).
    """
    try:
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise ImportError(
            "matplotlib is required; pip install 'woda[viz]'"
        ) from exc

    sim = episode.sim
    cfg = sim.config
    d = cfg.domain
    X, Y = sim.tide.X, sim.tide.Y
    nu = sim.viscosity.grid

    plt.ion()
    fig, ax = plt.subplots(figsize=(8, 7))
    manager = getattr(fig.canvas, "manager", None)
    if manager is not None and hasattr(manager, "set_window_title"):
        manager.set_window_title(title or f"WODA · {cfg.name}")
    ax.set_facecolor("#0b1c24")
    fig.patch.set_facecolor("#0b1c24")

    mesh = ax.pcolormesh(
        X, Y, np.log10(nu + 1e-12), shading="auto", cmap="YlGnBu_r"
    )
    cbar = fig.colorbar(mesh, ax=ax, fraction=0.046, pad=0.04)
    cbar.set_label("log₁₀ ν", color="#c8d8e0")
    cbar.ax.yaxis.set_tick_params(color="#c8d8e0")
    plt.setp(cbar.ax.yaxis.get_ticklabels(), color="#c8d8e0")

    step = max(1, X.shape[0] // 14)
    qv = ax.quiver(
        X[::step, ::step],
        Y[::step, ::step],
        np.zeros_like(X[::step, ::step]),
        np.zeros_like(Y[::step, ::step]),
        color="#e8f0f4",
        alpha=0.55,
        scale=25,
        width=0.0035,
    )

    (trail_line,) = ax.plot([], [], color="#ef4444", lw=1.2, alpha=0.75)
    penny_sc = ax.scatter(
        [], [], c="#ef4444", s=120, zorder=6, edgecolors="white", linewidths=1.0
    )
    suit_sc = ax.scatter(
        [],
        [],
        c="#7ec8c8",
        s=36,
        zorder=5,
        edgecolors="#0b1c24",
        linewidths=0.4,
    )

    ax.set_xlim(d.x_min, d.x_max)
    ax.set_ylim(d.y_min, d.y_max)
    ax.set_aspect("equal")
    ax.set_xlabel("x (m)", color="#c8d8e0")
    ax.set_ylabel("y (m)", color="#c8d8e0")
    ax.tick_params(colors="#9bb0bc")
    for spine in ax.spines.values():
        spine.set_color("#2a4554")
    status = ax.set_title("", color="#e8f0f4", fontsize=11)
    ax.text(
        0.02,
        0.02,
        "p/space = pause   ·   r = restart   ·   q = quit",
        transform=ax.transAxes,
        color="#8aa0ac",
        fontsize=8,
    )
    fig.tight_layout()

    frame_i = {"n": 0}
    held_keys: set = set()

    def on_key(event):
        key = event.key
        if key is None or key in held_keys:
            return  # ignore OS key-repeat (holding space used to stutter-step)
        held_keys.add(key)
        if key in (" ", "p"):
            episode.paused = not episode.paused
        elif key == "r":
            episode.restart()
        elif key in ("q", "escape"):
            plt.close(fig)

    def on_key_release(event):
        if event.key is not None:
            held_keys.discard(event.key)

    fig.canvas.mpl_connect("key_press_event", on_key)
    fig.canvas.mpl_connect("key_release_event", on_key_release)

    interval_s = max(0.001, cfg.episode.dt / max(realtime_factor, 1e-6))

    while plt.fignum_exists(fig.number):
        state = episode.step()
        frame_i["n"] += 1

        if frame_i["n"] % max(1, quiver_every) == 0:
            qv.set_UVC(state.ux[::step, ::step], state.uy[::step, ::step])

        if episode.trail:
            tx, ty = zip(*episode.trail)
            trail_line.set_data(tx, ty)
        else:
            trail_line.set_data([], [])

        if state.penny_active:
            penny_sc.set_offsets([state.penny_xy])
        else:
            penny_sc.set_offsets(np.empty((0, 2)))

        if state.suit_xy.size:
            suit_sc.set_offsets(state.suit_xy)
        else:
            suit_sc.set_offsets(np.empty((0, 2)))

        pause_tag = "  [PAUSED]" if episode.paused else ""
        best = (
            f"{state.best_distance:.2f} m"
            if np.isfinite(state.best_distance)
            else "—"
        )
        status.set_text(
            f"{cfg.name}  ·  t={state.t:.1f}s  ·  best→penny {best}"
            f"  ·  d_min viol {state.violations}{pause_tag}"
        )

        fig.canvas.draw_idle()
        fig.canvas.flush_events()
        plt.pause(interval_s)
