"""Leaderboard ranking and markdown export."""

from __future__ import annotations

from woda.benchmark.leaderboard import format_markdown, rank_rows, swarmopt_only
from woda.benchmark.metrics import EpisodeResult, SuiteSummary


def test_rank_rows_prefers_success_then_speed():
    rows = [
        {
            "world": "calm",
            "controller": "swarmopt_global",
            "success_rate": 0.0,
            "median_time_to_eps": None,
            "mean_final_best_distance": 5.0,
            "mean_violations": 0,
            "n_runs": 3,
        },
        {
            "world": "calm",
            "controller": "swarmopt_local",
            "success_rate": 1.0,
            "median_time_to_eps": 12.0,
            "mean_final_best_distance": 0.5,
            "mean_violations": 0,
            "n_runs": 3,
        },
        {
            "world": "calm",
            "controller": "swarmopt_unified",
            "success_rate": 1.0,
            "median_time_to_eps": 8.0,
            "mean_final_best_distance": 0.4,
            "mean_violations": 0,
            "n_runs": 3,
        },
    ]
    ranked = rank_rows(rows)
    assert ranked[0]["controller"] == "swarmopt_unified"
    assert ranked[0]["rank"] == 1
    assert ranked[1]["controller"] == "swarmopt_local"
    assert ranked[2]["controller"] == "swarmopt_global"


def test_format_markdown_swarmopt_section():
    summary = SuiteSummary(
        snapshot_id="test",
        created_at="2026-01-01T00:00:00Z",
        swarmopt_available=True,
        results=[
            EpisodeResult(
                world="calm",
                controller="swarmopt_global",
                seed=0,
                success=True,
                time_to_eps=10.0,
                final_best_distance=0.5,
                final_mean_distance=2.0,
                total_violations=0,
                t_max=25.0,
                epsilon=1.0,
                n_agents=10,
                steps=100,
                wall_time_sec=0.1,
            ),
            EpisodeResult(
                world="calm",
                controller="seek_penny",
                seed=0,
                success=True,
                time_to_eps=9.0,
                final_best_distance=0.2,
                final_mean_distance=1.0,
                total_violations=0,
                t_max=25.0,
                epsilon=1.0,
                n_agents=10,
                steps=100,
                wall_time_sec=0.1,
            ),
        ],
    )
    md = format_markdown(summary)
    assert "swarmopt_global" in md
    assert "seek_penny" in md  # baseline section
    assert "Rank" in md
    assert len(swarmopt_only(summary.leaderboard())) == 1
