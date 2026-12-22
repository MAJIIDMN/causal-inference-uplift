"""Part A, third question: who should get which email, and what does that earn?

A plan is a matrix with one row per customer and one column per arm (no email first), holding the
chance that the plan puts the customer in that arm.
"""

from __future__ import annotations

from typing import Any

import numpy as np
from causalkit.config import CostModel
from causalkit.core.registry import METRICS

from promo_uplift.parallel import each
from promo_uplift.study import Customers
from promo_uplift.uplift import Split, fit_split

PER = 1000
"""Money is reported per this many customers."""


def arm_scores(arm: np.ndarray, y: np.ndarray, predicted: np.ndarray) -> np.ndarray:
    """Doubly robust score of each customer's outcome in each arm (columns).

    Every arm had the same known chance in the experiment, so column means are unbiased for any
    `predicted` that did not use these customers' outcomes; a good one only narrows the interval.
    """
    arms = predicted.shape[1]
    got = arm[:, None] == np.arange(arms)
    return predicted + got * arms * (y[:, None] - predicted)


def price(
    plans: dict[str, np.ndarray], scores: np.ndarray, costs: CostModel, reference: str | None = None
) -> dict[str, dict[str, Any]]:
    """Profit over contacting nobody per 1,000 customers, and over the `reference` plan if named."""
    gain = scores - scores[:, [0]]

    def earned(plan: np.ndarray) -> np.ndarray:
        contacted = 1 - plan[:, 0]
        return (plan * gain).sum(axis=1) * costs.value_per_outcome - (
            contacted * costs.cost_per_contact
        )

    out = {}
    for name, plan in plans.items():
        per_customer = earned(plan)
        contacted = float(1 - plan[:, 0].mean())
        profit, ci = _mean(per_customer)
        spent = PER * contacted * costs.cost_per_contact
        out[name] = {
            "contacted": contacted,
            "extra_outcomes": PER * float((plan * gain).sum(axis=1).mean()),
            "cost": spent,
            "profit": profit,
            "ci": ci,
            "roi": profit / spent if spent else None,
        }
        if reference is not None:
            difference, ci = _mean(per_customer - earned(plans[reference]))
            out[name]["versus"] = {"profit": difference, "ci": ci}
    return out


def _mean(per_customer: np.ndarray) -> tuple[float, list[float]]:
    mean = float(per_customer.mean())
    margin = 1.96 * float(per_customer.std(ddof=1) / np.sqrt(len(per_customer)))
    return PER * mean, [PER * (mean - margin), PER * (mean + margin)]


def plans(split: Split, costs: CostModel) -> dict[str, np.ndarray]:
    """Every plan worth pricing, built from predictions only."""
    study = split.held_out.study
    share, effects = study.targeting.share, split.effects[study.targeting.learner]
    n = len(split.held_out)
    worth = effects * costs.value_per_outcome - costs.cost_per_contact

    def send(email: int, chance: np.ndarray | float) -> np.ndarray:
        plan = np.zeros((n, len(study.emails) + 1))
        plan[:, email + 1] = chance
        plan[:, 0] = 1 - plan[:, email + 1]
        return plan

    out = {"nobody": send(0, 0.0)}
    for i, email in enumerate(study.emails):
        out[f"{email} to all"] = send(i, 1.0)
    for i, email in enumerate(study.emails):
        top = np.zeros(n)
        top[np.argsort(-effects[:, i], kind="stable")[: round(n * share)]] = 1
        out[f"{email} to a random {share:.0%}"] = send(i, share)
        out[f"{email} to the top {share:.0%}"] = send(i, top)
        out[f"{email} where it pays"] = send(i, (worth[:, i] > 0).astype(float))
    choice = np.where(worth.max(axis=1) > 0, worth.argmax(axis=1) + 1, 0)
    out["best email per customer"] = np.eye(len(study.emails) + 1)[choice]
    return out


def _scores(split: Split) -> np.ndarray:
    return arm_scores(split.held_out.arm, split.outcome, split.predicted)


def _spend_scores(split: Split) -> np.ndarray:
    """Scores for dollars spent. Too few customers buy to model spend, so arm means stand in."""
    held_out = split.held_out
    spend = held_out.frame[held_out.study.targeting.spend].to_numpy(dtype=float)
    means = [spend[held_out.arm == i].mean() for i in range(len(held_out.arms))]
    return arm_scores(held_out.arm, spend, np.tile(means, (len(spend), 1)))


def _spend_costs(split: Split) -> CostModel:
    targeting = split.held_out.study.targeting
    return CostModel(
        cost_per_contact=targeting.costs.cost_per_contact, value_per_outcome=targeting.margin
    )


def evaluate_targeting(split: Split) -> dict[str, Any]:
    """Every plan on the held-out customers, against nobody and against the best single email."""
    targeting = split.held_out.study.targeting
    reference = f"{split.best_email} to all"
    made = plans(split, targeting.costs)
    best = made["best email per customer"]
    return {
        "costs": targeting.costs.model_dump(),
        "learner": targeting.learner,
        "customers": len(split.held_out),
        "reference": reference,
        "plans": price(made, _scores(split), targeting.costs, reference),
        "best_email_mix": dict(zip(split.held_out.arms, best.mean(axis=0).tolist(), strict=True)),
        "from_spend": price(made, _spend_scores(split), _spend_costs(split), reference),
        "margin": targeting.margin,
        "by_cost": profit_by_cost(split, targeting.costs.value_per_outcome, targeting.cost_grid),
    }


def profit_by_cost(split: Split, value: float, grid: list[float]) -> list[dict[str, Any]]:
    """The same plans remade and repriced at each cost per email."""
    scores, reference = _scores(split), f"{split.best_email} to all"
    rows = []
    for cost in grid:
        costs = CostModel(cost_per_contact=cost, value_per_outcome=value)
        rows.append({"cost": cost} | price(plans(split, costs), scores, costs, reference))
    return rows


def repeat_splits(customers: Customers, splits: int) -> dict[str, Any]:
    """Refit on new random halves: does the conclusion depend on which customers were held out?

    The halves overlap, so the spread across splits is not a standard error.
    """
    runs = each(lambda seed: _one_split(customers, seed), range(1, splits + 1))
    references = [reference for reference, _, _ in runs]
    scores = {key: [qinis[key] for _, qinis, _ in runs] for key in runs[0][1]}
    gaps = {name: [gap[name] for _, _, gap in runs] for name in runs[0][2]}
    return {
        "splits": splits,
        "best_email": {e: references.count(e) for e in customers.study.emails},
        "qini": [
            {"email": email, "learner": learner} | _spread(values)
            for (email, learner), values in scores.items()
        ],
        "profit_versus_reference": [
            {"plan": name} | _spread(values) for name, values in gaps.items()
        ],
    }


def _one_split(customers: Customers, seed: int) -> tuple[str, dict, dict[str, float]]:
    """Best single email, Qini by (email, learner), and each plan's profit over that email."""
    split = fit_split(customers, seed)
    qini = METRICS.create({"impl": "qini"})
    scores = {
        (email, learner): qini(split.ranking(learner, email))
        for email in customers.study.emails
        for learner in split.effects
    }
    costs = customers.study.targeting.costs
    priced = price(plans(split, costs), _scores(split), costs, f"{split.best_email} to all")
    return split.best_email, scores, {k: v["versus"]["profit"] for k, v in priced.items()}


def _spread(values: list[float]) -> dict[str, float]:
    return {
        "mean": float(np.mean(values)),
        "low": float(min(values)),
        "high": float(max(values)),
        "above_zero": float(np.mean(np.array(values) > 0)),
    }
