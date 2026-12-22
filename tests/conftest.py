from pathlib import Path

import pytest

from promo_uplift.study import load_study

ROOT = Path(__file__).parents[1]


@pytest.fixture
def study(monkeypatch):
    """The study on the committed synthetic sample; paths in configs are relative to the root."""
    monkeypatch.chdir(ROOT)
    return load_study("configs/sample.yaml")
