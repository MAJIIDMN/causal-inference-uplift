import numpy as np
import pytest

from promo_uplift.uplift import evaluate_uplift, fit_split


def metric(result, email, learner, name):
    rows = next(e for e in result["emails"] if e["email"] == email)["learners"]
    return next(r for r in rows if r["learner"] == learner)["metrics"][name]["value"]


def test_models_are_judged_on_customers_they_did_not_see(study):
    customers = study.load()

    split = fit_split(customers, seed=0)

    assert len(split.held_out) == len(customers) / 2
    assert split.effects["dr"].shape == (len(split.held_out), 2)
    train_ids = set(split.train_rows)
    assert not train_ids & set(split.held_out_rows)
    assert len(train_ids) + len(split.held_out_rows) == len(customers)


def test_every_arm_keeps_its_share_in_the_held_out_half(study):
    customers = study.load()

    split = fit_split(customers, seed=0)

    shares = [np.bincount(c.arm) / len(c) for c in (customers, split.held_out)]
    np.testing.assert_allclose(*shares, atol=0.002)


def test_learners_find_the_planted_effect_and_a_random_order_does_not(study):
    result = evaluate_uplift(fit_split(study.load(), seed=0))

    # In the sample the women's email works mainly on women's buyers.
    for learner in ("t", "x", "dr"):
        assert metric(result, "womens", learner, "qini") > 0.004
    assert abs(metric(result, "womens", "random", "qini")) < 0.004


def test_the_qini_curve_runs_from_nobody_to_the_average_effect_on_everybody(study):
    split = fit_split(study.load(), seed=0)
    result = evaluate_uplift(split)

    curve = result["emails"][0]["learners"][-1]["curve"]
    assert (curve["share"][0], curve["extra"][0]) == (0, 0)
    visit, arm = split.outcome, split.held_out.arm
    assert curve["share"][-1] == 1
    assert curve["extra"][-1] == pytest.approx(
        visit[arm == 1].mean() - visit[arm == 0].mean(), abs=1e-5
    )
    assert len(curve["share"]) <= 101
