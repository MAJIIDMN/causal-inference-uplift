from pathlib import Path

import pytest

from promo_uplift.observational import run_scenarios

CONFIGS = Path("configs/observational")
# Linear models keep this fast. They miss the curved targeting rule, so some bias remains.
ON_SAMPLE = {
    "dataset": {"impl": "campaign_log", "path": "data/sample/hillstrom.csv", "rows": 5000},
    "nuisance": {"propensity": "logistic", "outcome": "linear"},
}


@pytest.fixture(scope="module")
def results():
    with pytest.MonkeyPatch.context() as patch:
        patch.chdir(Path(__file__).parents[1])
        configs = [CONFIGS / "recorded.yaml", CONFIGS / "hidden.yaml"]
        out = run_scenarios(configs, seeds=20, overrides=ON_SAMPLE)
    return {s["name"]: s for s in out["scenarios"]}


def bias(scenario, estimator):
    return next(r for r in scenario["coverage"] if r["estimator"] == estimator)["bias"]


def test_adjusting_removes_most_of_the_bias_when_every_confounder_is_recorded(results):
    naive = bias(results["recorded"], "naive")

    assert naive > 0.03
    for estimator in ("regression", "ipw", "aipw"):
        assert abs(bias(results["recorded"], estimator)) < naive / 3


def test_hiding_recency_biases_every_estimator(results):
    for estimator in ("regression", "ipw", "aipw"):
        hidden = bias(results["hidden"], estimator)
        assert hidden > 0.02
        assert hidden > 2 * abs(bias(results["recorded"], estimator))


def test_the_hidden_scenario_really_hides_recency(results):
    assert "recency" in results["recorded"]["example"]["data"]["covariates"]
    assert "recency" not in results["hidden"]["example"]["data"]["covariates"]


def test_every_scenario_carries_overlap_and_sensitivity(results):
    for scenario in results.values():
        assert scenario["example"]["overlap"]["effective_sample_size"]["treated"]["effective"] > 0
        assert scenario["example"]["sensitivity"]["omitted_variable"]["robustness_value"] > 0
