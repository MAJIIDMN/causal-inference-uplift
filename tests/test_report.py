from promo_uplift.ab import analyse_ab
from promo_uplift.report import render_ab


def test_rates_are_shown_in_percent_and_amounts_as_numbers(study):
    ab = analyse_ab(study.load())

    lines = render_ab("sample", ab).splitlines()

    visit = next(line for line in lines if line.startswith("| visit | mens |"))
    spend = next(line for line in lines if line.startswith("| spend | mens |"))
    assert "%" in visit.split("|")[3]
    assert "%" not in spend.split("|")[3]


def test_a_broken_split_is_the_first_thing_the_report_says(study):
    ab = analyse_ab(study.load())
    ab["srm"] = {"p_value": 1e-6, "mismatch": True}

    assert "Find out why" in render_ab("sample", ab).splitlines()[2]
