"""Part B: what if nobody had randomised? Four versions of one campaign, each with a known truth."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import Any

from causalkit.config import load_config
from causalkit.coverage import coverage
from causalkit.pipeline import run

from promo_uplift.parallel import each


def run_scenarios(
    configs: Sequence[Path], seeds: int, overrides: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Each scenario once in full, then over many simulated campaigns for bias and coverage."""
    scenarios = each(lambda path: _scenario(Path(path), seeds, overrides), configs)
    return {"seeds": seeds, "scenarios": scenarios}


def _scenario(path: Path, seeds: int, overrides: dict[str, Any] | None) -> dict[str, Any]:
    config = load_config(path, overrides)
    example = run(config, ["estimate", "sensitivity"])
    example.pop("seconds")
    # By name, whatever params the config gave them.
    example["sensitivity"] = {r["impl"]: r for r in example["sensitivity"].values()}
    return {
        "name": config.name,
        "description": config.description,
        "example": example,
        "coverage": coverage(config, seeds),
    }
