"""Fixtures shared by every type of test. Tests never use the real internet, the users' data or other programs:
fake them here."""
from __future__ import annotations

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]          # the project folder (backend/tests/ -> the workspace)


@pytest.fixture
def project_root() -> Path:
    return ROOT
