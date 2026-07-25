"""Shared fixtures for WODA tests."""

from __future__ import annotations

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
WORLDS = ROOT / "configs" / "worlds"


@pytest.fixture
def worlds_dir() -> Path:
    return WORLDS
