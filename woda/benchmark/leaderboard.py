"""SwarmOpt-focused leaderboard: rank controllers on WODA worlds."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Union

from woda.benchmark.metrics import SuiteSummary

PathLike = Union[str, Path]


def rank_rows(rows: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Sort: higher success, then lower median time-to-ε, then lower miss."""

    def key(row: Dict[str, Any]):
        tte = row.get("median_time_to_eps")
        tte_sort = tte if tte is not None else float("inf")
        return (
            -float(row.get("success_rate", 0.0)),
            tte_sort,
            float(row.get("mean_final_best_distance", float("inf"))),
        )

    ranked = sorted(rows, key=key)
    out = []
    for i, row in enumerate(ranked, start=1):
        r = dict(row)
        r["rank"] = i
        out.append(r)
    return out


def swarmopt_only(rows: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    return [r for r in rows if str(r.get("controller", "")).startswith("swarmopt_")]


def format_markdown(
    summary: SuiteSummary,
    *,
    title: str = "WODA × SwarmOpt leaderboard",
    swarmopt_only_table: bool = True,
) -> str:
    """Render a ranked Markdown table from a suite snapshot."""
    rows = summary.leaderboard()
    if swarmopt_only_table:
        rows = swarmopt_only(rows)
    ranked = rank_rows(rows)

    lines = [
        f"# {title}",
        "",
        f"- **Snapshot:** `{summary.snapshot_id}`",
        f"- **Created:** {summary.created_at}",
        f"- **SwarmOpt available:** {summary.swarmopt_available}",
        "- **Primary:** median time-to-ε (lower better); failures never reach ε by `t_max`",
        "- **Rank:** success rate ↓, then median time-to-ε ↑, then mean best distance ↑",
        "",
        "| Rank | World | Controller | Success | Median time-to-ε | Mean best (m) | Mean d_min viol. | Runs |",
        "| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for r in ranked:
        tte = r["median_time_to_eps"]
        tte_s = f"{tte:.2f}s" if tte is not None else "fail"
        lines.append(
            f"| {r['rank']} | {r['world']} | `{r['controller']}` | "
            f"{r['success_rate']:.0%} | {tte_s} | "
            f"{r['mean_final_best_distance']:.2f} | "
            f"{r['mean_violations']:.1f} | {r['n_runs']} |"
        )

    if not ranked:
        lines.append("")
        lines.append("_No SwarmOpt controller rows — install `swarmopt` and re-run._")

    # Optional baseline section
    baseline = [r for r in summary.leaderboard() if r["controller"] == "seek_penny"]
    if baseline:
        lines.extend(["", "## Baseline (seek_penny)", ""])
        lines.append("| World | Success | Median time-to-ε | Mean best (m) |")
        lines.append("| --- | ---: | ---: | ---: |")
        for r in baseline:
            tte = r["median_time_to_eps"]
            tte_s = f"{tte:.2f}s" if tte is not None else "fail"
            lines.append(
                f"| {r['world']} | {r['success_rate']:.0%} | {tte_s} | "
                f"{r['mean_final_best_distance']:.2f} |"
            )

    lines.append("")
    return "\n".join(lines)


def write_csv(rows: Sequence[Dict[str, Any]], path: PathLike) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    ranked = rank_rows(list(rows))
    fieldnames = [
        "rank",
        "world",
        "controller",
        "n_runs",
        "success_rate",
        "median_time_to_eps",
        "mean_final_best_distance",
        "mean_violations",
    ]
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for row in ranked:
            writer.writerow(row)
    return path


def write_leaderboard_artifacts(
    summary: SuiteSummary,
    out_dir: PathLike,
    *,
    include_baseline: bool = True,
) -> Dict[str, Path]:
    """Write leaderboard.md + leaderboard.csv (+ full table with baseline in md)."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    md_path = out / "leaderboard.md"
    md_path.write_text(
        format_markdown(summary, swarmopt_only_table=True), encoding="utf-8"
    )

    so_rows = swarmopt_only(summary.leaderboard())
    csv_path = write_csv(so_rows, out / "leaderboard.csv")

    # Full ranked table including seek_penny for comparison
    if include_baseline:
        full_csv = write_csv(summary.leaderboard(), out / "leaderboard_full.csv")
    else:
        full_csv = csv_path

    return {
        "markdown": md_path,
        "csv": csv_path,
        "csv_full": full_csv,
    }
