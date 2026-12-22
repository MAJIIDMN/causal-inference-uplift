"""The numbers docs/MEMO.md quotes, taken from the result files so the two cannot drift apart."""

from __future__ import annotations

import json
from pathlib import Path

from promo_uplift.report import money_range, percent, whole_dollars
from promo_uplift.targeting import PER


def memo_numbers(results: Path) -> dict[str, str]:
    """What each number is -> the exact text the memo should contain."""
    ab, uplift, observational = (
        json.loads((results / f"{part}.json").read_text())
        for part in ("ab", "uplift", "observational")
    )
    targeting = uplift["targeting"]
    costs, plans = targeting["costs"], targeting["plans"]
    winner = targeting["reference"].removesuffix(" to all")
    other = next(p for p in plans if p.endswith(" to all") and p != targeting["reference"])
    best = plans["best email per customer"]

    def test(outcome: str, email: str) -> dict:
        return next(
            c
            for c in ab["comparisons"]
            if (c["outcome"], c["email"], c["against"]) == (outcome, email, "none")
        )

    def bias(scenario: str, estimator: str) -> dict:
        rows = next(s for s in observational["scenarios"] if s["name"] == scenario)["coverage"]
        return next(r for r in rows if r["estimator"] == estimator)

    visit, conversion = test("visit", winner), test("conversion", winner)
    second = test("visit", other.removesuffix(" to all"))
    spend = test("spend", winner)
    in_dollars = [
        PER * (targeting["margin"] * d - costs["cost_per_contact"])
        for d in (spend["difference"], *spend["ci"])
    ]
    break_even = costs["value_per_outcome"] * visit["difference"]
    beyond = next((row for row in targeting["by_cost"] if row["cost"] > break_even), None)
    if beyond is None:
        raise ValueError(f"targeting.cost_grid must go above the break-even ${break_even:.2f}")
    naive, hidden = bias("recorded", "naive"), bias("hidden", "aipw")
    lift = next(p for p in ab["next_test"] if p["outcome"] == "visit" and p["relative_lift"] == 0.1)
    return {
        "customers in the test": f"{ab['customers']:,}",
        "visit rate without email": percent(visit["control_mean"]),
        "visit rate, best email": percent(visit["mean"]),
        "extra visits, best email": f"{100 * visit['difference']:.1f} points",
        "extra visits, other email": f"{100 * second['difference']:.1f} points",
        "purchase rate without email": percent(conversion["control_mean"], 2),
        "purchase rate, best email": percent(conversion["mean"], 2),
        "cost per email": f"${costs['cost_per_contact']:.2f}",
        "value per visit": f"${costs['value_per_outcome']:.2f}",
        "profit, best email to all": _with_range(plans[targeting["reference"]]),
        "ROI, best email to all": percent(plans[targeting["reference"]]["roi"], 0),
        "profit, other email to all": _with_range(plans[other]),
        "profit measured in spend": f"{whole_dollars(in_dollars[0])} "
        f"({money_range(in_dollars[1:])})",
        "personalising against one email": _with_range(best["versus"]),
        "break-even cost per email": f"${break_even:.2f}",
        f"personalising at ${beyond['cost']:.2f} an email": _with_range(
            beyond["best email per customer"]
        ),
        "customers per arm, next test": f"{lift['per_arm']:,}",
        "true effect, observational": percent(naive["mean_truth"]),
        "naive estimate, observational": percent(naive["mean_truth"] + naive["bias"]),
        "adjusted estimate, reason hidden": percent(hidden["mean_truth"] + hidden["bias"]),
    }


def _with_range(value: dict) -> str:
    return f"{whole_dollars(value['profit'])} ({money_range(value['ci'])})"


def missing_from(memo: str, numbers: dict[str, str]) -> list[str]:
    """Names of the numbers whose text is not in the memo, ignoring line breaks."""
    text = " ".join(memo.split())
    return [name for name, value in numbers.items() if value not in text]
