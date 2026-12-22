import pandas as pd

from promo_uplift.sample import COLUMNS, make_sample


def test_the_committed_sample_is_what_the_script_makes(study):
    committed = pd.read_csv(study.data)

    pd.testing.assert_frame_equal(make_sample(), committed)
    assert list(committed) == COLUMNS
    assert study.data.stat().st_size < 1_000_000


def test_only_visitors_buy_and_only_buyers_spend():
    sample = make_sample()

    assert (sample.visit >= sample.conversion).all()
    assert ((sample.spend > 0) == (sample.conversion == 1)).all()
