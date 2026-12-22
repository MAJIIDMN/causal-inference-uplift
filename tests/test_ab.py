import numpy as np
import pandas as pd
import pytest

from promo_uplift.ab import analyse_ab, holm


def small_test(study, tmp_path, counts):
    """`counts`: arm label -> (customers, visitors). Covariates are the same mix in every arm."""
    rows = []
    for arm, (n, visitors) in counts.items():
        rows.append(
            pd.DataFrame(
                {
                    "segment": arm,
                    "visit": (np.arange(n) < visitors).astype(int),
                    "conversion": (np.arange(n) < visitors // 2).astype(int),
                    "spend": np.where(np.arange(n) < visitors // 2, 50.0, 0.0),
                    "recency": np.arange(n) % 12 + 1,
                    "history": 100.0 + np.arange(n) % 7,
                    "mens": np.arange(n) % 2,
                    "womens": np.arange(n) % 3 % 2,
                    "newbie": np.arange(n) % 2,
                    "zip_code": "Urban",
                    "channel": np.where(np.arange(n) % 2, "Web", "Phone"),
                }
            )
        )
    path = tmp_path / "test.csv"
    pd.concat(rows).to_csv(path, index=False)
    return study.model_copy(update={"data": path}).load()


def result(ab, outcome, email, against="none"):
    return next(
        r
        for r in ab["comparisons"]
        if (r["outcome"], r["email"], r["against"]) == (outcome, email, against)
    )


def test_rates_lift_and_interval_match_a_hand_worked_example(study, tmp_path):
    customers = small_test(
        study,
        tmp_path,
        {"No E-Mail": (1000, 100), "Mens E-Mail": (1000, 180), "Womens E-Mail": (1000, 150)},
    )

    mens = result(analyse_ab(customers), "visit", "mens")

    assert mens["control_mean"] == pytest.approx(0.10)
    assert mens["mean"] == pytest.approx(0.18)
    assert mens["difference"] == pytest.approx(0.08)
    # 1.96 * sqrt(0.18 * 0.82 / 1000 + 0.10 * 0.90 / 1000) = 0.0302
    assert mens["ci"] == pytest.approx([0.0498, 0.1102], abs=2e-4)
    assert mens["lift"]["estimate"] == pytest.approx(0.8)


def test_the_two_emails_are_compared_with_each_other(study, tmp_path):
    customers = small_test(
        study,
        tmp_path,
        {"No E-Mail": (1000, 100), "Mens E-Mail": (1000, 180), "Womens E-Mail": (1000, 150)},
    )

    duel = result(analyse_ab(customers), "visit", "mens", against="womens")

    assert duel["difference"] == pytest.approx(0.03)


def test_a_broken_three_way_split_raises_the_alarm(study, tmp_path):
    fair = {"No E-Mail": (1000, 100), "Mens E-Mail": (1020, 180), "Womens E-Mail": (985, 150)}
    broken = fair | {"Womens E-Mail": (800, 120)}

    assert not analyse_ab(small_test(study, tmp_path, fair))["srm"]["mismatch"]
    assert analyse_ab(small_test(study, tmp_path, broken))["srm"]["mismatch"]


def test_arms_that_differ_before_the_email_are_named(study):
    customers = study.load()
    skewed = customers.frame.assign(
        recency=customers.frame.recency.where(customers.arm != 1, customers.frame.recency + 3)
    )

    clean = analyse_ab(customers)["balance"]
    worst = analyse_ab(type(customers)(skewed, customers.arm, study))["balance"]

    assert all(b["largest"] < 0.1 for b in clean)
    assert next(b for b in worst if b["email"] == "mens")["covariate"] == "recency"


def test_holm_matches_the_textbook_example():
    assert holm([0.01, 0.04, 0.03, 0.005]) == pytest.approx([0.03, 0.06, 0.06, 0.02])


def test_the_next_test_is_sized_for_relative_lifts(study):
    plan = analyse_ab(study.load())["next_test"]

    visit = {p["relative_lift"]: p["per_arm"] for p in plan if p["outcome"] == "visit"}
    assert visit[0.1] > visit[0.2] > 0
    assert {p["outcome"] for p in plan} == {"visit", "conversion"}
