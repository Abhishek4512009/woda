"""World config loading and validation."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from woda.world.config import (
    AgentConfig,
    Domain,
    WorldConfig,
    load_world_config,
    world_config_from_dict,
)


def test_load_calm_world(worlds_dir: Path):
    cfg = load_world_config(worlds_dir / "calm.yaml")
    assert cfg.name == "calm"
    assert len(cfg.moons) == 8
    assert cfg.domain.nx == 65
    assert cfg.agents.n == 12
    assert cfg.agents.boundaries == "clamp"


def test_load_spring_tide(worlds_dir: Path):
    cfg = load_world_config(worlds_dir / "spring_tide.yaml")
    assert cfg.name == "spring_tide"
    assert len(cfg.zones) == 3
    assert cfg.agents.n == 16


def test_world_from_dict_moon_omega():
    data = {
        "name": "mini",
        "base_nu": 1e-6,
        "domain": {
            "x_min": 0,
            "x_max": 1,
            "y_min": 0,
            "y_max": 1,
            "nx": 3,
            "ny": 3,
        },
        "moons": [
            {
                "name": "m",
                "period": 10.0,
                "amplitude": 0.1,
                "pattern": "uniform",
            }
        ],
        "penny": {"x": 0.5, "y": 0.5},
    }
    cfg = world_config_from_dict(data)
    assert cfg.moons[0].omega == pytest.approx(2 * np.pi / 10.0)


def test_world_rejects_empty_moons():
    with pytest.raises(ValueError):
        WorldConfig(
            name="bad",
            domain=Domain(),
            moons=(),
            base_nu=1e-6,
        )


def test_agent_config_rejects_bad_boundary():
    with pytest.raises(ValueError):
        AgentConfig(boundaries="teleport")


def test_load_staggered_deploy_world(worlds_dir: Path):
    cfg = load_world_config(worlds_dir / "staggered_deploy.yaml")
    assert cfg.name == "staggered_deploy"
    assert len(cfg.moons) == 8
    assert len(cfg.schedule.times) >= 3
    assert 0.0 <= cfg.penny.x <= cfg.domain.x_max
    assert 0.0 <= cfg.penny.y <= cfg.domain.y_max
