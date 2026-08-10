"""Optional matplotlib visualization for ocean snapshots."""

from __future__ import annotations

from pathlib import Path
from typing import Optional, Union

import numpy as np

from woda.ocean.simulator import OceanSimulator

PathLike = Union[str, Path]


def plot_ocean_frame(
    sim: OceanSimulator,
    t: Optional[float] = None,
    out_path: Optional[PathLike] = None,
    show: bool = False,
):
    """Plot viscosity map, tide quiver, and penny at time t (default: now)."""
    try:
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise ImportError(
            "matplotlib is required for visualization; pip install woda[viz]"
        ) from exc

    if t is None:
        t = sim.t
    else:
        # Evaluate fields at requested t without mutating sim.t permanently
        pass

    ux, uy = sim.tide.velocity_grid(t if t is not None else sim.t)
    nu = sim.viscosity.grid
    X, Y = sim.tide.X, sim.tide.Y

    fig, ax = plt.subplots(figsize=(7, 6))
    mesh = ax.pcolormesh(X, Y, nu, shading="auto", cmap="YlGnBu")
    fig.colorbar(mesh, ax=ax, label="ν (m²/s)")

    # Subsample quiver for readability
    step = max(1, X.shape[0] // 12)
    ax.quiver(
        X[::step, ::step],
        Y[::step, ::step],
        ux[::step, ::step],
        uy[::step, ::step],
        color="0.2",
        alpha=0.7,
        scale=None,
    )

    if sim.penny.active:
        ax.scatter(
            [sim.penny.x],
            [sim.penny.y],
            c="#ef4444",
            s=100,
            zorder=5,
            label="penny",
            edgecolors="white",
            linewidths=1.0,
        )
        ax.legend(loc="upper right")

    ax.set_aspect("equal")
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")
    ax.set_title(f"{sim.config.name}  ·  t = {t:.2f} s")
    fig.tight_layout()

    if out_path is not None:
        Path(out_path).parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out_path, dpi=140)
    if show:
        plt.show()
    else:
        plt.close(fig)
    return fig


def plot_penny_track(
    times: np.ndarray,
    xs: np.ndarray,
    ys: np.ndarray,
    sim: OceanSimulator,
    out_path: Optional[PathLike] = None,
    show: bool = False,
):
    """Plot penny trajectory over the viscosity field."""
    try:
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise ImportError(
            "matplotlib is required for visualization; pip install woda[viz]"
        ) from exc

    X, Y = sim.tide.X, sim.tide.Y
    nu = sim.viscosity.grid

    fig, ax = plt.subplots(figsize=(7, 6))
    mesh = ax.pcolormesh(X, Y, nu, shading="auto", cmap="YlGnBu")
    fig.colorbar(mesh, ax=ax, label="ν (m²/s)")
    ax.plot(xs, ys, color="#1a3a4a", lw=1.4, label="penny path")
    ax.scatter([xs[0]], [ys[0]], c="#2a6f6f", s=50, zorder=5, label="drop")
    ax.scatter([xs[-1]], [ys[-1]], c="#ef4444", s=90, zorder=5, label="end",
               edgecolors="white", linewidths=0.8)    ax.set_aspect("equal")
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")
    ax.set_title(f"{sim.config.name}  ·  track 0→{times[-1]:.1f} s")
    ax.legend(loc="upper right")
    fig.tight_layout()

    if out_path is not None:
        Path(out_path).parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out_path, dpi=140)
    if show:
        plt.show()
    else:
        plt.close(fig)
    return fig
