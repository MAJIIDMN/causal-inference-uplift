import pytest

from promo_uplift.study import load_study


def test_customers_keep_every_arm_and_know_the_control(study):
    customers = study.load()

    assert customers.arms == ["none", "mens", "womens"]
    assert len(customers) == 6000
    assert set(customers.arm) == {0, 1, 2}


def test_one_email_against_no_email_drops_the_other_email(study):
    customers = study.load()

    data = customers.against_control("womens", "visit")

    assert len(data) == (customers.arm != 1).sum()
    assert data.t.sum() == (customers.arm == 2).sum()
    assert not {"conversion", "spend"} & set(data.x)


def test_a_missing_file_says_how_to_get_it(study, tmp_path):
    with pytest.raises(FileNotFoundError, match="make data"):
        study.model_copy(update={"data": tmp_path / "hillstrom.csv"}).load()


def test_an_arm_that_is_not_in_the_study_is_refused(study):
    broken = study.model_copy(update={"emails": {"mens": "Mens E-Mail"}})

    with pytest.raises(ValueError, match="Womens E-Mail"):
        broken.load()


def test_an_outcome_cannot_be_a_covariate(tmp_path):
    config = tmp_path / "study.yaml"
    config.write_text(
        "name: x\ndata: x.csv\ncontrol: none\nemails: {a: A}\noutcomes: [visit]\n"
        "numeric: [visit]\ntargeting: {costs: {cost_per_contact: 1, value_per_outcome: 1}}\n"
    )

    with pytest.raises(ValueError, match="visit"):
        load_study(config)
