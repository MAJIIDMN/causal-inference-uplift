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


def write(folder: Path, part: str, result: dict[str, Any] | list, text: str) -> str:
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
        rate = c["outcome"] != "spend"
        show = (lambda v: percent(v, 2)) if rate else (lambda v: number(v, 2))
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
            "rates are percentage points; spend is dollars per customer. P-values are Holm-adjusted over all "
            'rows. "Detectable" is the true difference this test finds 80% of the time.\n',
            "## Size of the next test\n",
            "Customers per arm to find a relative lift 80% of the time at the 5% level:\n",
            table(["outcome", "rate without email", "lift to find", "per arm"], plan),
        ]
    )
