"""Benchmark episode smoke tests."""

from __future__ import annotations

from pathlib import Path

import pytest

from woda.agents.controllers import seek_penny_controls
from woda.benchmark.episode import run_episode
from woda.benchmark.suite import run_suite, save_snapshot
from woda.world.config import load_world_config


def test_seek_episode_returns_metrics(worlds_dir: Path):
    cfg = load_world_config(worlds_dir / "analytic_uniform.yaml")

    def factory(fleet, config):
        return lambda fleet, penny: seek_penny_controls(fleet, penny, gain=1.0)

    result = run_episode(
        cfg, factory, controller_name="seek_penny", seed=0, t_max=2.0
    )
    assert result.world == "analytic_uniform"
    assert result.steps > 0
    assert result.final_best_distance >= 0
    assert result.t_max == 2.0


def test_suite_snapshot_roundtrip(worlds_dir: Path, tmp_path: Path):
    summary = run_suite(
        [worlds_dir / "analytic_uniform.yaml"],
        controllers={
            "seek_penny": lambda fleet, config: (
                lambda fleet, penny: seek_penny_controls(fleet, penny, gain=1.0)
            )
        },
        seeds=(0,),
        t_max=1.0,
        snapshot_id="test",
    )
    path = save_snapshot(summary, tmp_path)
    assert path.exists()
    board = summary.leaderboard()
    assert len(board) == 1
    assert board[0]["controller"] == "seek_penny"


def test_export_trace_writes_swarmopt_style_csv(tmp_path, worlds_dir):
    from woda.agents.controllers import seek_penny_controls
    from woda.benchmark.episode import EpisodeResult  # noqa: F401  (ensure importable)
    from woda.benchmark.trace import CSV_COLUMNS, trace_episode, write_episode_csv
    from woda.world.config import load_world_config

    cfg = load_world_config(worlds_dir / "calm.yaml")
    rows = trace_episode(
        cfg,
        lambda fleet, config: seek_penny_controls,
        controller_name="seek_penny",
        t_max=2.0,
        every=5,
    )
    out = tmp_path / "trace.csv"
    write_episode_csv(out, rows)

    header = out.read_text().splitlines()
    assert header[0] == ",".join(CSV_COLUMNS)
    assert len(header) > 1  # header + at least one data row
    assert rows[-1]["world"] == "calm"
