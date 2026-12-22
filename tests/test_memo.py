import json
from pathlib import Path

import pytest

from promo_uplift.memo import memo_numbers, missing_from

AB = {
    "customers": 3000,
    "comparisons": [
        {
            "outcome": o,
            "email": e,
            "against": "none",
            "control_mean": 0.10,
            "mean": 0.18,
            "difference": 0.08,
            "ci": [0.05, 0.11],
        }
        for o in ("visit", "conversion", "spend")
        for e in ("mens", "womens")
    ],
    "next_test": [{"outcome": "visit", "relative_lift": 0.1, "per_arm": 13791}],
}


def plan(profit, versus):
    return {
        "profit": profit,
        "ci": [profit - 20, profit + 20],
        "roi": profit / 100,
        "extra_outcomes": 80.0,
        "versus": {"profit": versus, "ci": [versus - 10, versus + 10]},
    }


BEST = "best email per customer"
UPLIFT = {
    "targeting": {
        "costs": {"cost_per_contact": 0.1, "value_per_outcome": 3.0},
        "margin": 0.3,
        "reference": "mens to all",
        "plans": {
            "mens to all": plan(140, 0),
            "womens to all": plan(38, -102),
            BEST: plan(133, -7),
        },
        "by_cost": [
            {"cost": 0.1, BEST: plan(133, -7)},
            {"cost": 0.25, BEST: plan(-19, 6)},
            {"cost": 0.3, BEST: plan(1, 52)},
        ],
    }
}
OBSERVATIONAL = {
    "scenarios": [
        {"name": n, "coverage": [{"estimator": e, "bias": b, "mean_truth": 0.045}]}
        for n, e, b in (("recorded", "naive", 0.0485), ("hidden", "aipw", 0.026))
    ]
}


@pytest.fixture
def results(tmp_path):
    for name, content in (("ab", AB), ("uplift", UPLIFT), ("observational", OBSERVATIONAL)):
        (tmp_path / f"{name}.json").write_text(json.dumps(content))
    return tmp_path


def test_numbers_are_worded_as_a_memo_quotes_them(results):
    numbers = memo_numbers(results)

    assert numbers["profit, best email to all"] == "$140 ($120 to $160)"
    # 3.00 a visit * 0.08 extra visits.
    assert numbers["break-even cost per email"] == "$0.24"
    assert numbers["personalising at $0.25 an email"] == "-$19 (-$39 to $1)"
    # 1000 * (0.3 * 0.08 - 0.10) dollars.
    assert numbers["profit measured in spend"] == "-$76 (-$85 to -$67)"
    assert numbers["naive estimate, observational"] == "9.3%"


def test_a_number_the_memo_does_not_quote_is_reported(results):
    numbers = memo_numbers(results)
    memo = " ".join(v for k, v in numbers.items() if k != "break-even cost per email")

    assert missing_from(memo, numbers) == ["break-even cost per email"]


def test_a_cost_grid_that_stops_too_early_is_explained(results):
    short = json.loads((results / "uplift.json").read_text())
    short["targeting"]["by_cost"] = short["targeting"]["by_cost"][:1]
    (results / "uplift.json").write_text(json.dumps(short))

    with pytest.raises(ValueError, match=r"cost_grid.*\$0\.24"):
        memo_numbers(results)


def test_the_memo_quotes_the_committed_results(study):
    numbers = memo_numbers(Path("reports/hillstrom"))

    assert missing_from(Path("docs/MEMO.md").read_text(), numbers) == []
