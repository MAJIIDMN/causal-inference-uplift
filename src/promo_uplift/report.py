"""Markdown for each part, written next to the JSON it was made from."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from causalkit.report import table


def number(value: float | None, digits: int = 4) -> str:
    if value is None:
        return "n/a"
    text = f"{value:,.{digits}f}"
    return text.lstrip("-") if float(text.replace(",", "")) == 0 else text


def between(pair: list[float] | None, digits: int = 4) -> str:
    return "n/a" if pair is None else f"{number(pair[0], digits)} to {number(pair[1], digits)}"


def percent(value: float | None, digits: int = 1) -> str:
    return "n/a" if value is None else f"{value:.{digits}%}"


def p_text(p: float) -> str:
    return "< 0.001" if p < 0.001 else f"{p:.3f}"


def write(folder: Path, part: str, result: dict[str, Any], text: str) -> str:
    """`<part>.md` and `<part>.json` in the study's folder; returns the Markdown."""
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{part}.md").write_text(text)
    (folder / f"{part}.json").write_text(json.dumps(result, indent=2, default=float) + "\n")
    return text


def render_ab(name: str, ab: dict[str, Any]) -> str:
    sizes = ", ".join(f"{a['arm']} {a['customers']:,}" for a in ab["arms"])
    srm = (
        "**The arm sizes do not fit an equal split. Find out why before using this report.**"
        if ab["srm"]["mismatch"]
        else "The arm sizes fit an equal split"
    )
    balance = "; ".join(
        f"{b['email']} {b['largest']:.3f} (`{b['covariate']}`)" for b in ab["balance"]
    )
    rows = []
    for c in ab["comparisons"]:
        show = (lambda v: percent(v, 2)) if c["rate"] else (lambda v: number(v, 2))
        rows.append(
            [
                c["outcome"],
                c["email"] if c["against"] == "none" else f"{c['email']} vs {c['against']}",
                show(c["control_mean"]),
                show(c["mean"]),
                f"{show(c['difference'])} ({show(c['ci'][0])} to {show(c['ci'][1])})",
                percent(c["lift"]["estimate"]) if c["lift"] else "n/a",
                p_text(c["p_holm"]),
                show(c["detectable_effect"]),
            ]
        )
    header = [
        "outcome",
        "email",
        "without",
        "with",
        "difference (95% interval)",
        "lift",
        "adjusted p",
        "detectable",
    ]
    plan = [
        [
            p["outcome"],
            percent(p["baseline"], 2),
            percent(p["relative_lift"], 0),
            f"{p['per_arm']:,}",
        ]
        for p in ab["next_test"]
    ]
    return "\n".join(
        [
            f"# A/B analysis: {name}\n",
            f"{ab['customers']:,} customers: {sizes}. {srm} (chi-square p = "
            f"{ab['srm']['p_value']:.2f}). Largest standardised difference in a covariate: "
            f"{balance}; below 0.1 counts as balanced.\n",
            table(header, rows),
            '"Without" is no email, or the second email in an email-vs-email row. Differences in '
            "rates are percentage points; other outcomes are averages per customer. P-values are Holm-adjusted over all "
            'rows. "Detectable" is the true difference this test finds 80% of the time.\n',
            "## Size of the next test\n",
            "Customers per arm to find a relative lift 80% of the time at the 5% level:\n",
            table(["outcome", "rate without email", "lift to find", "per arm"], plan),
        ]
    )


def render_uplift(name: str, result: dict[str, Any]) -> str:
    uplift, targeting = result["uplift"], result["targeting"]
    costs = targeting["costs"]
    parts = [
        f"# Uplift and targeting: {name}\n",
        f"Fitted on {uplift['train']:,} customers, judged on {uplift['held_out']:,} others. "
        f"Outcome: `{uplift['outcome']}`.\n",
        "## Can the models rank customers?\n",
    ]
    labels = list(uplift["emails"][0]["learners"][0]["metrics"])
    for email in uplift["emails"]:
        parts += [
            f"### {email['email']} email ({email['customers']:,} held-out customers)\n",
            table(
                ["learner", *labels],
                [
                    [
                        r["learner"],
                        *[
                            f"{number(m['value'])} ({between(m['ci'])})"
                            for m in r["metrics"].values()
                        ],
                    ]
                    for r in email["learners"]
                ],
            ),
        ]
    parts += [
        "Qini 0 is a random order. AUUC of a random order is half the average effect. Brackets are "
        "95% bootstrap intervals over the held-out customers.\n",
        "## What each plan earns\n",
        f"Per 1,000 customers, against contacting nobody. An email costs "
        f"${costs['cost_per_contact']:.2f} and one more `{uplift['outcome']}` is worth "
        f"${costs['value_per_outcome']:.2f}; both are assumptions. Predictions come from the "
        f"`{targeting['learner']}` learner.\n",
        _plans(targeting),
        f'"Profit from spend" prices the same plans with the dollars customers spent, at a '
        f"{targeting['margin']:.0%} margin, instead of a value per visit.\n",
        "Best email per customer: "
        + ", ".join(f"{k} {v:.1%}" for k, v in targeting["best_email_mix"].items())
        + ".\n",
        "## If an email cost more\n",
        "Contacting nobody earns $0, so a plan below that should not be sent at all.\n",
        _by_cost(targeting),
    ]
    if result.get("repeats"):
        parts.append(_repeats(result["repeats"], targeting["reference"]))
    return "\n".join(parts)


def whole_dollars(value: float) -> str:
    # Rounded first, so that -0.4 does not print as -$0.
    whole = round(value)
    return f"-${-whole:,}" if whole < 0 else f"${whole:,}"


def money_range(pair: list[float]) -> str:
    return f"{whole_dollars(pair[0])} to {whole_dollars(pair[1])}"


def _plans(targeting: dict[str, Any]) -> str:
    header = ["plan", "contacted", "extra outcomes", "cost", "profit (95% interval)", "ROI"]
    header += [f"against {targeting['reference']}", "profit from spend"]
    rows = [
        [
            name,
            percent(p["contacted"]),
            number(p["extra_outcomes"], 1),
            whole_dollars(p["cost"]),
            f"{whole_dollars(p['profit'])} ({money_range(p['ci'])})",
            percent(p["roi"], 0),
            f"{whole_dollars(p['versus']['profit'])} ({money_range(p['versus']['ci'])})",
            f"{whole_dollars(spend['profit'])} ({money_range(spend['ci'])})",
        ]
        for (name, p), spend in zip(
            targeting["plans"].items(), targeting["from_spend"].values(), strict=True
        )
        if name != "nobody"
    ]
    return table(header, rows)


def _by_cost(targeting: dict[str, Any]) -> str:
    reference, best = targeting["reference"], "best email per customer"
    rows = [
        [
            f"${row['cost']:.2f}",
            whole_dollars(row[reference]["profit"]),
            whole_dollars(row[best]["profit"]),
            money_range(row[best]["ci"]),
            percent(row[best]["contacted"]),
            f"{whole_dollars(row[best]['versus']['profit'])} ({money_range(row[best]['versus']['ci'])})",
        ]
        for row in targeting["by_cost"]
    ]
    return table(
        ["cost per email", reference, best, "95% interval", "contacted", "difference"], rows
    )


def _repeats(repeats: dict[str, Any], reference: str) -> str:
    def cells(row: dict[str, Any], show) -> list[str]:
        spread = f"{show(row['low'])} to {show(row['high'])}"
        return [show(row["mean"]), spread, percent(row["above_zero"], 0)]

    qini = [[r["email"], r["learner"], *cells(r, number)] for r in repeats["qini"]]
    profit = [[r["plan"], *cells(r, whole_dollars)] for r in repeats["profit_versus_reference"]]
    best = ", ".join(f"{e} {n}" for e, n in repeats["best_email"].items())
    return "\n".join(
        [
            f"## The same analysis on {repeats['splits']} other random halves\n",
            f"Best single email in the training half: {best}. The halves share customers, so the "
            "range below is not a confidence interval.\n",
            table(["email", "learner", "mean Qini", "range", "above 0"], qini),
            f"Profit per 1,000 customers against {reference}:\n",
            table(["plan", "mean", "range", "above 0"], profit),
        ]
    )


def render_observational(result: dict[str, Any]) -> str:
    scenarios = result["scenarios"]
    first = scenarios[0]["coverage"]
    truth = scenarios[0]["example"]["data"]["true_ate"]
    rows = [
        [
            s["name"],
            *[f"{number(r['bias'])} ({percent(r['coverage'], 0)})" for r in s["coverage"]],
        ]
        for s in scenarios
    ]
    parts = [
        "# If the campaign had not been randomised\n",
        f"Simulated campaigns on real customers, {result['seeds']} per scenario. The email truly "
        f"raises the visit rate by {percent(truth, 1)} on average.\n",
        "Bias of each estimator, and in brackets how often its 95% interval held the truth:\n",
        table(["scenario", *[r["estimator"] for r in first]], rows),
        *[f"- **{s['name']}**: {s['description']}" for s in scenarios],
        "",
    ]
    for s in scenarios:
        parts.append(_scenario(s))
    return "\n".join(parts)


def _scenario(scenario: dict[str, Any]) -> str:
    example = scenario["example"]
    overlap, sensitivity = example["overlap"], example["sensitivity"]
    e_value, omitted = sensitivity["e_value"], sensitivity["omitted_variable"]
    sizes = "; ".join(
        f"{arm} {v['rows']:,} customers worth {v['effective']:,.0f}"
        for arm, v in overlap["effective_sample_size"].items()
    )
    estimates = [
        [r["estimator"], percent(r["estimate"], 2), _percents(r["ci"]), r["covers_truth"]]
        for r in example["ate"]
    ]
    benchmarks = [
        [f"{b['times']:g}x {b['covariate']}", percent(b["adjusted"], 2)]
        for b in omitted["benchmarks"]
    ]
    ratio = (
        f"E-value of `{e_value['estimator']}` {e_value['e_value']:.2f} "
        f"({e_value['e_value_ci']:.2f} for the interval)"
        if e_value["e_value"]
        else "E-value n/a"
    )
    return "\n".join(
        [
            f"## {scenario['name']}: one campaign in detail\n",
            table(["estimator", "effect", "95% interval", "holds the truth"], estimates),
            f"Overlap: after weighting, {sizes}. {overlap['clipped_share']:.1%} of propensities "
            "were clipped.\n",
            f"Sensitivity: {ratio}. Robustness value {omitted['robustness_value']:.1%}. Estimate "
            "of the linear regression after a hidden confounder as strong as:\n",
            table(["confounder", "effect left"], benchmarks),
        ]
    )


def _percents(pair: list[float]) -> str:
    return f"{percent(pair[0], 2)} to {percent(pair[1], 2)}"
