"""Part A, second question: whom does each email move? Learned on one half, judged on the other."""

from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property
from typing import Any

import numpy as np
from causalkit.core.registry import CATE, METRICS
from causalkit.metrics import Ranking, bootstrap_intervals
from causalkit.nuisance import Nuisances
from sklearn.model_selection import train_test_split

from promo_uplift.study import Customers


@dataclass(frozen=True)
class Split:
    """Held-out customers next to what models fitted on the other customers predict for them."""

    held_out: Customers
    train_rows: np.ndarray
    held_out_rows: np.ndarray
    effects: dict[str, np.ndarray]
    """Learner -> predicted effect of each email (columns, config order) on the target outcome."""
    predicted: np.ndarray
    """Predicted target outcome of each customer in each arm (columns: none, then emails)."""
    best_email: str
    """The email with the higher average outcome among the training customers."""
    seed: int

    @cached_property
    def outcome(self) -> np.ndarray:
        return self.held_out.frame[self.held_out.study.targeting.outcome].to_numpy(dtype=float)

    def ranking(self, learner: str, email: str) -> Ranking:
        """Held-out customers who got this email or none, with the learner's prediction."""
        arm = self.held_out.arms.index(email)
        rows = np.isin(self.held_out.arm, (0, arm))
        return Ranking(
            score=self.effects[learner][rows, arm - 1],
            y=self.outcome[rows],
            t=(self.held_out.arm[rows] == arm).astype(int),
        )


def fit_split(customers: Customers, seed: int) -> Split:
    study, outcome = customers.study, customers.study.targeting.outcome
    y = customers.frame[outcome].to_numpy()
    strata = customers.arm * 2 + (y > 0)
    train_rows, held_out_rows = train_test_split(
        np.arange(len(customers)),
        test_size=study.uplift.test_size,
        random_state=seed,
        stratify=strata,
    )
    train, held_out = customers.take(train_rows), customers.take(held_out_rows)
    x = held_out.frame[[*study.numeric, *study.categorical]]

    effects: dict[str, list[np.ndarray]] = {s.label: [] for s in study.uplift.learners}
    predicted = []
    for email in study.emails:
        data = train.pair(email, outcome)
        nuisances = Nuisances(data, study.nuisance, seed)
        for spec in study.uplift.learners:
            effects[spec.label].append(CATE.create(spec).fit(nuisances).predict(x))
        for arm in (0, 1) if not predicted else (1,):
            rows = data.t == arm
            predicted.append(nuisances.outcome_model().fit(data.x[rows], data.y[rows]).predict(x))
    means = [y[train_rows][train.arm == i].mean() for i in range(1, len(customers.arms))]
    return Split(
        held_out,
        train_rows,
        held_out_rows,
        {name: np.column_stack(columns) for name, columns in effects.items()},
        np.column_stack(predicted),
        customers.arms[1 + int(np.argmax(means))],
        seed,
    )


def evaluate_uplift(split: Split) -> dict[str, Any]:
    """Ranking quality per email and learner, with bootstrap intervals over held-out customers."""
    config = split.held_out.study.uplift
    metrics = {spec.label: METRICS.create(spec) for spec in config.metrics}
    emails = []
    for email in split.held_out.study.emails:
        learners = []
        for learner in split.effects:
            ranking = split.ranking(learner, email)
            intervals = bootstrap_intervals(metrics, ranking, config.bootstrap, split.seed)
            learners.append(
                {
                    "learner": learner,
                    "metrics": {
                        name: {"value": metric(ranking), "ci": intervals[name]}
                        for name, metric in metrics.items()
                    },
                    "curve": _curve(ranking),
                }
            )
        emails.append({"email": email, "customers": len(ranking.y), "learners": learners})
    return {
        "train": len(split.train_rows),
        "held_out": len(split.held_out),
        "outcome": split.held_out.study.targeting.outcome,
        "emails": emails,
    }


def _curve(ranking: Ranking, points: int = 101) -> dict[str, list[float]]:
    """Qini curve as extra outcomes per customer when the top share is emailed.

    causalkit divides by the customers of both arms; dividing by the emailed ones makes the end
    point the average effect. Interpolated to `points`: enough for a plot, small enough to commit.
    """
    curve, share = ranking.qini_curve, np.linspace(0, 1, points)
    extra = np.interp(share, curve.fraction, curve.value) / ranking.t.mean()
    return {"share": share.round(4).tolist(), "extra": extra.round(6).tolist()}
