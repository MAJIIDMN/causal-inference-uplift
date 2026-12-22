"""Part A, first question: did either email change what customers did?"""

from __future__ import annotations

from typing import Any

import numpy as np
from causalkit.core.registry import EXPERIMENTS, StageSpec
from causalkit.experiment import SRM_ALPHA
from causalkit.overlap import balance_table
from causalkit.power import sample_size_proportions
from scipy import stats

from promo_uplift.study import Customers

RELATIVE_LIFTS = (0.1, 0.2, 0.5)


def holm(p_values: list[float]) -> list[float]:
    """Holm's step-down adjustment: keeps the chance of any false alarm at the nominal level."""
    p = np.asarray(p_values)
    order = np.argsort(p)
    stepped = np.maximum.accumulate(p[order] * np.arange(len(p), 0, -1))
    adjusted = np.empty(len(p))
    adjusted[order] = np.minimum(stepped, 1)
    return adjusted.tolist()


def analyse_ab(customers: Customers) -> dict[str, Any]:
    """Every email against no email, and the emails against each other, on every outcome."""
    study = customers.study
    emails = list(study.emails)
    versus = [(e, "none") for e in emails]
    versus += [(a, b) for i, a in enumerate(emails) for b in emails[i + 1 :]]
    test = EXPERIMENTS.create(StageSpec(impl="diff_in_means"))

    comparisons = []
    for outcome in study.outcomes:
        rate = bool(customers.frame[outcome].isin((0, 1)).all())
        for email, against in versus:
            r = test.analyse(customers.pair(email, outcome, against))
            comparisons.append(
                {
                    "outcome": outcome,
                    "rate": rate,
                    "email": email,
                    "against": against,
                    "control_mean": r["control"]["mean"],
                    "mean": r["treated"]["mean"],
                    "difference": r["difference"],
                    "ci": r["ci"],
                    "lift": r["relative_lift"],
                    "p_value": r["p_value"],
                    "detectable_effect": r["detectable_effect"]["difference"],
                }
            )
    for row, p in zip(comparisons, holm([c["p_value"] for c in comparisons]), strict=True):
        row["p_holm"] = p

    sizes = np.bincount(customers.arm, minlength=len(customers.arms))
    p = float(stats.chisquare(sizes).pvalue)
    return {
        "customers": len(customers),
        "arms": [
            {"arm": a, "customers": int(n)} for a, n in zip(customers.arms, sizes, strict=True)
        ],
        "srm": {"p_value": p, "mismatch": p < SRM_ALPHA},
        "balance": [_worst_balance(customers, email) for email in emails],
        "comparisons": comparisons,
        "next_test": _next_test(customers),
    }


def _worst_balance(customers: Customers, email: str) -> dict[str, Any]:
    data = customers.pair(email, customers.study.outcomes[0])
    worst = max(balance_table(data, np.ones(len(data))), key=lambda r: abs(r["raw"]))
    return {"email": email, "covariate": worst["covariate"], "largest": abs(worst["raw"])}


def _next_test(customers: Customers) -> list[dict[str, Any]]:
    """Customers per arm that find a relative lift 80% of the time, for the 0/1 outcomes."""
    control = customers.frame[customers.arm == 0]
    rows = []
    for outcome in customers.study.outcomes:
        rate = float(control[outcome].mean())
        if not control[outcome].isin((0, 1)).all():
            continue
        for lift in RELATIVE_LIFTS:
            size = sample_size_proportions(rate, rate * lift).treated
            rows.append(
                {"outcome": outcome, "baseline": rate, "relative_lift": lift, "per_arm": size}
            )
    return rows
