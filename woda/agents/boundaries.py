"""Domain boundary handling for suits (and optionally the penny)."""

from __future__ import annotations

from typing import Tuple

from woda.world.config import Domain

BOUNDARY_MODES = frozenset({"clamp", "wrap", "no_flux"})


def apply_boundary(
    x: float,
    y: float,
    domain: Domain,
    mode: str = "clamp",
    prev_x: float | None = None,
    prev_y: float | None = None,
) -> Tuple[float, float]:
    """Project (x, y) onto / into the domain according to ``mode``.

    Modes
    -----
    clamp
        Clip to the box (default Phase 1 penny behavior).
    wrap
        Toroidal wrap on each axis.
    no_flux
        Reflect across the edge (coast). Uses ``prev_*`` when provided so a
        step that crossed the wall mirrors back; otherwise clamps.
    """
    if mode not in BOUNDARY_MODES:
        raise ValueError(f"Unknown boundary mode {mode!r}; expected one of {sorted(BOUNDARY_MODES)}")

    if mode == "clamp":
        return _clamp(x, y, domain)
    if mode == "wrap":
        return _wrap(x, y, domain)
    return _no_flux(x, y, domain, prev_x, prev_y)


def _clamp(x: float, y: float, domain: Domain) -> Tuple[float, float]:
    return (
        min(max(x, domain.x_min), domain.x_max),
        min(max(y, domain.y_min), domain.y_max),
    )


def _wrap(x: float, y: float, domain: Domain) -> Tuple[float, float]:
    w, h = domain.width, domain.height
    xx = (x - domain.x_min) % w + domain.x_min
    yy = (y - domain.y_min) % h + domain.y_min
    # Keep upper edge representable as x_max when floating dust lands on it
    if xx >= domain.x_max:
        xx = domain.x_min
    if yy >= domain.y_max:
        yy = domain.y_min
    return float(xx), float(yy)


def _no_flux(
    x: float,
    y: float,
    domain: Domain,
    prev_x: float | None,
    prev_y: float | None,
) -> Tuple[float, float]:
    """Reflect over the crossed edge; fall back to clamp if no previous point."""
    if prev_x is None or prev_y is None:
        return _clamp(x, y, domain)

    nx, ny = x, y
    if nx < domain.x_min:
        nx = domain.x_min + (domain.x_min - nx)
    elif nx > domain.x_max:
        nx = domain.x_max - (nx - domain.x_max)

    if ny < domain.y_min:
        ny = domain.y_min + (domain.y_min - ny)
    elif ny > domain.y_max:
        ny = domain.y_max - (ny - domain.y_max)

    # If still outside (corner double-cross), clamp
    return _clamp(nx, ny, domain)
