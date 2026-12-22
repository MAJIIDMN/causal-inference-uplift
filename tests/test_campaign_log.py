import numpy as np
import pytest
from causalkit.core.registry import DATASETS
from causalkit.core.schema import DataSchema

import promo_uplift.campaign_log  # noqa: F401

SAMPLE = "data/sample/hillstrom.csv"


def log(monkeypatch, study, **params):
    schema = DataSchema(treatment="emailed", outcome="visit", numeric=["history"])
    spec = {"impl": "campaign_log", "path": SAMPLE, "rows": 4000} | params
    return DATASETS.create(spec, schema=schema).load()


@pytest.fixture
def make(monkeypatch, study):
    return lambda **params: log(monkeypatch, study, **params)


def test_the_true_effect_averages_to_what_was_asked_for(make):
    frame = make(effect=0.05)

    assert frame.true_effect.mean() == pytest.approx(0.05, abs=1e-6)
    assert frame.true_effect.std() > 0.01


def test_recent_buyers_are_emailed_more_and_visit_more_anyway(make):
    frame = make()

    recent = frame.recency <= 4
    assert frame.emailed[recent].mean() > frame.emailed[~recent].mean() + 0.2
    unsent = frame[frame.emailed == 0]
    assert unsent.visit[unsent.recency <= 4].mean() > unsent.visit[unsent.recency > 4].mean()


def test_treatment_follows_the_stated_propensity(make):
    frame = make(rows=6000)

    for low, high in ((0, 0.3), (0.3, 0.5), (0.5, 1)):
        band = frame[frame.true_propensity.between(low, high)]
        noise = 4 * np.sqrt(0.25 / len(band))
        assert band.emailed.mean() == pytest.approx(band.true_propensity.mean(), abs=noise)


def test_zero_selection_is_a_fair_coin(make):
    assert make(selection=0).true_propensity.nunique() == 1


def test_a_seed_gives_one_dataset_and_another_seed_another(make):
    assert make(seed=1).equals(make(seed=1))
    assert not make(seed=1).equals(make(seed=2))


def test_more_rows_than_customers_are_refused(make):
    with pytest.raises(ValueError, match="6000"):
        make(rows=7000)
