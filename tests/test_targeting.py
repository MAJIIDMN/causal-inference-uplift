import numpy as np
import pytest
from causalkit.config import CostModel

from promo_uplift.targeting import (
    arm_scores,
    evaluate_targeting,
    plans,
    price,
    profit_by_cost,
    repeat_splits,
)
from promo_uplift.uplift import fit_split

COSTS = CostModel(cost_per_contact=0.1, value_per_outcome=3.0)


def everybody(arm, rows, arms=3):
    plan = np.zeros((rows, arms))
    plan[:, arm] = 1
    return plan


def test_profit_of_a_plan_worked_by_hand():
    # Three arms at 1/3 each, no outcome model: a visit counts three times in its own arm.
    scores = arm_scores(np.array([0, 1, 2]), np.array([0.0, 1.0, 1.0]), np.zeros((3, 3)))

    value = price({"all": everybody(1, 3)}, scores, COSTS)["all"]

    # Email 1 brings 3 visits / 3 customers = 1 visit each: 3.00 - 0.10 = 2.90 per customer.
    assert value["profit"] == pytest.approx(2900)
    assert value["contacted"] == 1
    assert value["roi"] == pytest.approx(29)


def simulate(seed, rows=3000):
    """A test where email 2 works only for half of the customers, and a poor outcome model."""
    rng = np.random.default_rng(seed)
    likes = rng.random(rows) < 0.5
    chance = np.column_stack([np.full(rows, 0.1), np.full(rows, 0.16), np.where(likes, 0.3, 0.05)])
    arm = rng.integers(0, 3, rows)
    y = (rng.random(rows) < chance[np.arange(rows), arm]).astype(float)
    personal = np.where(likes[:, None], [0, 0, 1], [0, 1, 0]).astype(float)
    return likes, arm, y, personal


def test_intervals_hold_the_true_profit_even_with_a_useless_outcome_model():
    # Truth per 1,000 customers: 1000 * (3 * mean effect - 0.10).
    truth = {"personal": 1000 * (3 * (0.2 + 0.06) / 2 - 0.1), "all": 1000 * (3 * 0.06 - 0.1)}
    hits, errors = [], []
    for seed in range(200):
        _, arm, y, personal = simulate(seed)
        scores = arm_scores(arm, y, np.full((len(y), 3), 0.5))
        priced = price({"personal": personal, "all": everybody(1, len(y))}, scores, COSTS, "all")
        low, high = priced["personal"]["versus"]["ci"]
        hits.append(low <= truth["personal"] - truth["all"] <= high)
        errors.append(priced["personal"]["profit"] - truth["personal"])

    assert np.mean(hits) >= 0.9
    assert abs(np.mean(errors)) < 3 * np.std(errors) / np.sqrt(200)


def test_a_plan_does_not_differ_from_itself():
    _, arm, y, _ = simulate(0)
    scores = arm_scores(arm, y, np.zeros((len(y), 3)))

    versus = price({"all": everybody(1, len(y))}, scores, COSTS, "all")["all"]["versus"]

    assert versus == {"profit": 0, "ci": [0, 0]}


def test_plans_respect_the_budget_and_send_at_most_one_email(study):
    made = plans(fit_split(study.load(), seed=0), COSTS)

    for name, plan in made.items():
        np.testing.assert_allclose(plan.sum(axis=1), 1, err_msg=name)
    contacted = {name: 1 - plan[:, 0].mean() for name, plan in made.items()}
    assert contacted["mens to all"] == contacted["womens to all"] == 1
    assert contacted["womens to the top 30%"] == pytest.approx(0.3)
    assert contacted["womens to a random 30%"] == pytest.approx(0.3)


def test_nobody_is_contacted_when_an_email_costs_more_than_a_visit_earns(study):
    dear = CostModel(cost_per_contact=5, value_per_outcome=3)

    made = plans(fit_split(study.load(), seed=0), dear)

    assert made["best email per customer"][:, 0].all()


def test_targeting_pays_once_an_email_costs_more_than_the_average_customer_returns(study):
    # Planted: the men's email is worth 3 * 0.12 = 0.36 to everybody, the women's 0.54 to buyers.
    rows = profit_by_cost(fit_split(study.load(), seed=0), 3.0, [0.0, 0.45])

    gap = [r["best email per customer"]["profit"] - r["mens to all"]["profit"] for r in rows]
    assert gap[1] > gap[0]


def test_the_value_of_a_visit_is_checked_against_money_actually_spent(study):
    split = fit_split(study.load(), seed=0)

    check = evaluate_targeting(split)["from_spend"]["mens to all"]

    # Same plan by hand: difference in mean spend at the assumed margin, minus the email.
    spend, arm = split.held_out.frame.spend, split.held_out.arm
    extra = spend[arm == 1].mean() - spend[arm == 0].mean()
    assert check["profit"] == pytest.approx(1000 * (0.3 * extra - 0.1), rel=0.05)


def test_repeated_splits_report_the_spread_of_every_learner(study):
    out = repeat_splits(study.load(), splits=3)

    womens = {r["learner"]: r for r in out["qini"] if r["email"] == "womens"}
    assert womens["dr"]["mean"] > womens["random"]["mean"]
    assert 0 <= womens["dr"]["above_zero"] <= 1
    assert out["splits"] == 3
    assert "best email per customer" in {r["plan"] for r in out["profit_versus_reference"]}
