"""The study config, and the customers of a multi-arm email test."""

from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml
from causalkit.config import CostModel, NuisanceConfig, UpliftConfig, deep_merge
from causalkit.core.schema import CausalData, DataSchema
from causalkit.data.validate import validate
from pydantic import BaseModel, ConfigDict, Field, model_validator


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Targeting(_Strict):
    """How a plan is chosen and what it earns."""

    costs: CostModel
    outcome: str = "visit"
    learner: str = Field("dr", description="Label from `uplift.learners`; fixed before the run.")
    spend: str = Field("spend", description="Outcome in money, to check `value_per_outcome`.")
    margin: float = Field(0.3, gt=0, le=1, description="Share of spend that is profit.")
    share: float = Field(0.3, gt=0, lt=1, description="Contacted share of the budget plans.")
    cost_grid: list[float] = Field([0.0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5])


class Study(_Strict):
    name: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
    data: Path
    arm_column: str = "segment"
    control: str
    emails: dict[str, str] = Field(description="Short name -> label in the arm column.")
    outcomes: list[str] = Field(min_length=1)
    numeric: list[str] = []
    categorical: list[str] = []
    seed: int = 0
    nuisance: NuisanceConfig = NuisanceConfig()
    uplift: UpliftConfig = UpliftConfig()
    splits: int = Field(20, ge=0, description="Repeated train/held-out splits; 0 skips them.")
    targeting: Targeting
    output_dir: Path = Path("runs")

    @model_validator(mode="after")
    def _consistent(self) -> Study:
        both = {*self.outcomes, self.arm_column} & {*self.numeric, *self.categorical}
        if both:
            raise ValueError(f"measured after the email, so not usable as covariates: {both}")
        for role in ("outcome", "spend"):
            if getattr(self.targeting, role) not in self.outcomes:
                raise ValueError(f"targeting.{role} must be one of {self.outcomes}")
        learners = [s.label for s in self.uplift.learners]
        if self.targeting.learner not in learners:
            raise ValueError(f"targeting.learner must be one of {learners}")
        return self

    @property
    def folder(self) -> Path:
        return self.output_dir / self.name

    def load(self) -> Customers:
        if not self.data.exists():
            raise FileNotFoundError(f"{self.data} not found; run `make data` to download it")
        frame = pd.read_csv(self.data)
        labels = {self.control: 0} | {v: i for i, v in enumerate(self.emails.values(), 1)}
        found = set(frame[self.arm_column].astype(str))
        if found != set(labels):
            raise ValueError(f"arms in the data {sorted(found)}, in the config {sorted(labels)}")
        return Customers(frame, frame[self.arm_column].map(labels).to_numpy(), self)


@dataclass(frozen=True)
class Customers:
    """Everybody in the test. `arm` is 0 for no email, then 1, 2, ... in config order."""

    frame: pd.DataFrame
    arm: np.ndarray
    study: Study

    def __len__(self) -> int:
        return len(self.frame)

    @cached_property
    def arms(self) -> list[str]:
        return ["none", *self.study.emails]

    def take(self, rows: np.ndarray) -> Customers:
        return Customers(self.frame.iloc[rows].reset_index(drop=True), self.arm[rows], self.study)

    def pair(self, email: str, outcome: str, against: str = "none") -> CausalData:
        """Two arms as a two-arm test, `email` being the treated one."""
        arm = self.arms.index(email)
        kept = np.isin(self.arm, (self.arms.index(against), arm))
        schema = DataSchema(
            treatment="emailed",
            outcome=outcome,
            numeric=self.study.numeric,
            categorical=self.study.categorical,
        )
        return validate(self.frame[kept].assign(emailed=(self.arm[kept] == arm) * 1), schema)


def load_study(path: str | Path, overrides: dict[str, Any] | None = None) -> Study:
    """Load YAML; `extends: other.yaml`, next to this file, is merged underneath."""
    path = Path(path)
    data = yaml.safe_load(path.read_text()) or {}
    parent = data.pop("extends", None)
    if parent:
        data = deep_merge(yaml.safe_load((path.parent / parent).read_text()), data)
    return Study.model_validate(deep_merge(data, overrides or {}))
