"""Part B's data: real customers, but marketing chose who got the email.

Covariates come from the experiment file. Who is emailed and who visits are drawn from the formulas
below, so the propensity and the effect of every customer are known. The shape of both formulas is
invented; `recency`, `history` and `channel` drive both, which makes them the confounders.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from causalkit.core.registry import DATASETS
from causalkit.core.schema import DataSchema
from pydantic import BaseModel, ConfigDict, Field
from scipy.optimize import brentq
from scipy.special import expit

COVARIATES = ["recency", "history", "mens", "womens", "zip_code", "newbie", "channel"]


class CampaignLogParams(BaseModel):
    model_config = ConfigDict(extra="forbid")
    path: Path = Field(Path("data/raw/hillstrom.csv"), description="Where the customers come from.")
    rows: int = Field(20_000, ge=100, description="Customers drawn without replacement.")
    selection: float = Field(1.0, ge=0, description="Log-odds of an email per SD of the score.")
    email_share: float = Field(0.4, gt=0, lt=1)
    effect: float = Field(0.045, gt=0, lt=0.2, description="Average effect on the visit rate.")
    seed: int = 0


def targeting_score(x: pd.DataFrame) -> pd.Series:
    """Marketing's rule: recent buyers, big spenders, and most of all customers who are both."""
    recent, big = x.recency <= 4, x.history > 200
    return 1.0 * recent + 0.6 * big + 0.8 * (recent & big) + 0.5 * (x.channel == "Multichannel")


def visit_rate(x: pd.DataFrame) -> pd.Series:
    """Chance of a visit without an email, between about 5% and 30%."""
    return expit(
        -2.3
        + 0.8 * (x.recency <= 4)
        - 0.03 * x.recency
        + 0.25 * np.log(x.history / 150)
        + 0.3 * (x.channel == "Multichannel")
        + 0.3 * (x.zip_code == "Rural")
        - 0.4 * x.newbie
    )


def email_effect(x: pd.DataFrame, average: float) -> pd.Series:
    """Buyers of women's products respond four times as strongly as the others."""
    weight = 1.0 + 3.0 * x.womens
    return average * weight / weight.mean()


class CampaignLog:
    def __init__(self, params: CampaignLogParams, schema: DataSchema):
        self.params = params
        self.schema = schema

    def load(self) -> pd.DataFrame:
        p = self.params
        if not p.path.exists():
            raise FileNotFoundError(f"{p.path} not found; run `make data` to download it")
        customers = pd.read_csv(p.path, usecols=COVARIATES)
        if p.rows > len(customers):
            raise ValueError(f"{p.path} has {len(customers)} customers, {p.rows} were asked for")
        rng = np.random.default_rng(p.seed)
        x = customers.iloc[rng.choice(len(customers), p.rows, replace=False)]
        x = x.reset_index(drop=True)

        score = targeting_score(x)
        logits = p.selection * (score - score.mean()) / score.std()
        shift = brentq(lambda s: expit(logits + s).mean() - p.email_share, -20, 20)
        propensity = expit(logits + shift)
        emailed = (rng.random(p.rows) < propensity).astype(int)
        effect = email_effect(x, p.effect)
        visit = rng.random(p.rows) < visit_rate(x) + emailed * effect
        return x.assign(
            **{self.schema.treatment: emailed, self.schema.outcome: visit.astype(int)},
            true_propensity=propensity,
            true_effect=effect,
        )


@DATASETS.register("campaign_log", CampaignLogParams)
def campaign_log(params: CampaignLogParams, schema: DataSchema) -> CampaignLog:
    """Hillstrom's customers with a simulated, targeted email of known effect."""
    return CampaignLog(params, schema)
