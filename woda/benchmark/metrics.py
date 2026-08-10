"""Episode-level performance metrics for WODA."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class EpisodeResult:
    """One controller × world × seed run."""

    world: str
    controller: str
    seed: int
    success: bool
    time_to_eps: Optional[float]  # seconds; None if never reached ε
    final_best_distance: float
    final_mean_distance: float
    total_violations: int
    t_max: float
    epsilon: float
    n_agents: int
    steps: int
    wall_time_sec: float
    notes: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class SuiteSummary:
    """Aggregated leaderboard rows for a snapshot."""

    snapshot_id: str
    created_at: str
    swarmopt_available: bool
    results: List[EpisodeResult] = field(default_factory=list)

    def leaderboard(self) -> List[Dict[str, Any]]:
        """Median time-to-ε by (world, controller); failures count separately."""
        from collections import defaultdict
        import statistics

        groups: Dict[tuple, List[EpisodeResult]] = defaultdict(list)
        for r in self.results:
            groups[(r.world, r.controller)].append(r)

        rows = []
        for (world, controller), runs in sorted(groups.items()):
            successes = [r for r in runs if r.success and r.time_to_eps is not None]
            ttes = [r.time_to_eps for r in successes]
            rows.append(
                {
                    "world": world,
                    "controller": controller,
                    "n_runs": len(runs),
                    "success_rate": len(successes) / len(runs) if runs else 0.0,
                    "median_time_to_eps": (
                        float(statistics.median(ttes)) if ttes else None
                    ),
                    "mean_final_best_distance": float(
                        sum(r.final_best_distance for r in runs) / len(runs)
                    ),
                    "mean_violations": float(
                        sum(r.total_violations for r in runs) / len(runs)
                    ),
                }
            )
        return rows

    def to_dict(self) -> Dict[str, Any]:
        return {
            "snapshot_id": self.snapshot_id,
            "created_at": self.created_at,
            "swarmopt_available": self.swarmopt_available,
            "results": [r.to_dict() for r in self.results],
            "leaderboard": self.leaderboard(),
        }
