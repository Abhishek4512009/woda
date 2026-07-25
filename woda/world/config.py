"""YAML/JSON world config schema and loaders.

Phase 0 locked defaults
-----------------------
- Units: metres (m), seconds (s), kinematic viscosity m²/s.
- Model: 2D kinematic tide field + static viscosity zones (not shallow-water PDE).
- Sensing: penny position fully known to the objective (range-limited sensing later).
- Suits (Phase 2): enact SwarmOpt intent under tide + drag ∝ ν; soft d_min.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

import yaml

PathLike = Union[str, Path]


@dataclass(frozen=True)
class Domain:
    """Axis-aligned 2D ocean domain in metres."""

    x_min: float = 0.0
    x_max: float = 100.0
    y_min: float = 0.0
    y_max: float = 100.0
    nx: int = 64
    ny: int = 64

    def __post_init__(self) -> None:
        if self.x_max <= self.x_min or self.y_max <= self.y_min:
            raise ValueError("Domain extents must be positive")
        if self.nx < 2 or self.ny < 2:
            raise ValueError("Grid must be at least 2×2")

    @property
    def width(self) -> float:
        return self.x_max - self.x_min

    @property
    def height(self) -> float:
        return self.y_max - self.y_min

    @property
    def dx(self) -> float:
        return self.width / (self.nx - 1)

    @property
    def dy(self) -> float:
        return self.height / (self.ny - 1)


@dataclass(frozen=True)
class Moon:
    """One harmonic tide driver (period, phase, amplitude, spatial pattern)."""

    name: str
    period: float  # seconds
    phase: float = 0.0  # radians at t=0
    amplitude: float = 1.0  # m/s peak contribution scale
    # Spatial pattern for velocity basis A_i(x,y):
    #   uniform — constant vector (ux, uy)
    #   shear_x — amplitude * y_norm * (1, 0)
    #   shear_y — amplitude * x_norm * (0, 1)
    #   gyre — counterclockwise gyre scaled by amplitude
    pattern: str = "uniform"
    ux: float = 1.0
    uy: float = 0.0

    def __post_init__(self) -> None:
        if self.period <= 0:
            raise ValueError(f"Moon {self.name!r}: period must be > 0")
        if self.pattern not in {"uniform", "shear_x", "shear_y", "gyre"}:
            raise ValueError(
                f"Moon {self.name!r}: unknown pattern {self.pattern!r}"
            )

    @property
    def omega(self) -> float:
        """Angular frequency ω = 2π / P."""
        return 2.0 * 3.141592653589793 / self.period


@dataclass(frozen=True)
class LiquidZone:
    """Named viscosity region (axis-aligned rectangle for Phase 1)."""

    name: str
    nu: float  # kinematic viscosity m²/s
    x_min: float
    x_max: float
    y_min: float
    y_max: float

    def __post_init__(self) -> None:
        if self.nu < 0:
            raise ValueError(f"Zone {self.name!r}: nu must be >= 0")
        if self.x_max < self.x_min or self.y_max < self.y_min:
            raise ValueError(f"Zone {self.name!r}: invalid bounds")

    def contains(self, x: float, y: float) -> bool:
        return (
            self.x_min <= x <= self.x_max and self.y_min <= y <= self.y_max
        )


@dataclass(frozen=True)
class PennyEvent:
    """Target drop: initial position and optional diffusion coefficient."""

    x: float
    y: float
    t_drop: float = 0.0
    diffusion: float = 0.0  # m²/s; 0 = pure advection


@dataclass(frozen=True)
class DeploySchedule:
    """Swarm injection times (seconds). Used from Phase 3 onward."""

    times: Tuple[float, ...] = (0.0,)

    def __post_init__(self) -> None:
        if not self.times:
            raise ValueError("Deploy schedule must include at least one time")
        if any(t < 0 for t in self.times):
            raise ValueError("Deploy times must be >= 0")
        if list(self.times) != sorted(self.times):
            raise ValueError("Deploy times must be non-decreasing")


@dataclass(frozen=True)
class Episode:
    """Simulation clock and convergence threshold."""

    dt: float = 0.1
    t_max: float = 200.0
    epsilon: float = 1.0  # metres — time-to-ε threshold
    seed: int = 0


@dataclass(frozen=True)
class AgentConfig:
    """Suit parameters: drag scale, separation, boundaries, swim cap."""

    n: int = 10
    d_min: float = 1.0
    nu_ref: float = 1.0e-6
    boundaries: str = "clamp"  # clamp | wrap | no_flux
    max_swim: float = 1.0

    def __post_init__(self) -> None:
        if self.n < 1:
            raise ValueError("agents.n must be >= 1")
        if self.d_min < 0:
            raise ValueError("agents.d_min must be >= 0")
        if self.nu_ref < 0:
            raise ValueError("agents.nu_ref must be >= 0")
        if self.max_swim < 0:
            raise ValueError("agents.max_swim must be >= 0")
        if self.boundaries not in {"clamp", "wrap", "no_flux"}:
            raise ValueError(
                f"agents.boundaries must be clamp|wrap|no_flux, got {self.boundaries!r}"
            )


@dataclass(frozen=True)
class WorldConfig:
    """Complete reproducible ocean-world fixture."""

    name: str
    domain: Domain
    moons: Tuple[Moon, ...]
    base_nu: float
    zones: Tuple[LiquidZone, ...] = ()
    penny: PennyEvent = field(default_factory=lambda: PennyEvent(50.0, 50.0))
    schedule: DeploySchedule = field(default_factory=DeploySchedule)
    episode: Episode = field(default_factory=Episode)
    agents: AgentConfig = field(default_factory=AgentConfig)
    description: str = ""

    def __post_init__(self) -> None:
        if not self.moons:
            raise ValueError("World must define at least one moon")
        if self.base_nu < 0:
            raise ValueError("base_nu must be >= 0")
        p = self.penny
        d = self.domain
        if not (d.x_min <= p.x <= d.x_max and d.y_min <= p.y <= d.y_max):
            raise ValueError("Penny drop must lie inside the domain")


def _as_tuple(items: Sequence[Any], cls: type) -> tuple:
    return tuple(cls(**item) if isinstance(item, dict) else item for item in items)


def world_config_from_dict(data: Dict[str, Any]) -> WorldConfig:
    """Build a WorldConfig from a plain dict (YAML/JSON)."""
    domain = Domain(**data["domain"])
    moons = _as_tuple(data["moons"], Moon)
    zones = _as_tuple(data.get("zones", []), LiquidZone)
    penny_raw = data.get("penny", {"x": 50.0, "y": 50.0})
    penny = PennyEvent(**penny_raw)
    schedule_raw = data.get("schedule", {"times": [0.0]})
    if "times" in schedule_raw:
        schedule = DeploySchedule(times=tuple(float(t) for t in schedule_raw["times"]))
    else:
        schedule = DeploySchedule(**schedule_raw)
    episode = Episode(**data.get("episode", {}))
    agents = AgentConfig(**data.get("agents", {}))
    return WorldConfig(
        name=data["name"],
        domain=domain,
        moons=moons,
        base_nu=float(data["base_nu"]),
        zones=zones,
        penny=penny,
        schedule=schedule,
        episode=episode,
        agents=agents,
        description=data.get("description", ""),
    )


def load_world_config(path: PathLike) -> WorldConfig:
    """Load a world config from YAML or JSON."""
    path = Path(path)
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() in {".yaml", ".yml"}:
        data = yaml.safe_load(text)
    elif path.suffix.lower() == ".json":
        data = json.loads(text)
    else:
        raise ValueError(f"Unsupported config format: {path.suffix}")
    if not isinstance(data, dict):
        raise ValueError(f"Config root must be a mapping: {path}")
    return world_config_from_dict(data)


def find_configs_dir() -> Path:
    """Return repo configs/worlds directory when running from a checkout."""
    here = Path(__file__).resolve()
    # woda/world/config.py → repo root
    root = here.parents[2]
    return root / "configs"
