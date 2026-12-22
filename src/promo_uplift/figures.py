"""The README's figures, drawn from uplift.json. Needs the `figures` extra."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

BLUE, ORANGE = "#257de0", "#f47230"
INK, MUTED, GRID = "#191919", "#666666", "#e7e7e7"
plt.rcParams.update(
    {
        "font.size": 10,
        "text.color": INK,
        "axes.labelcolor": MUTED,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "axes.edgecolor": GRID,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "lines.solid_capstyle": "round",
    }
)


def draw(results: Path, out: Path) -> list[Path]:
    uplift = json.loads((results / "uplift.json").read_text())
    out.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, figure in (("qini", _qini(uplift)), ("cost", _cost(uplift["targeting"]))):
        paths.append(out / f"{name}.png")
        figure.savefig(paths[-1], dpi=160, bbox_inches="tight", facecolor="white")
        plt.close(figure)
    return paths


def _qini(uplift: dict):
    emails, learner = uplift["uplift"]["emails"], uplift["targeting"]["learner"]
    figure, axes = plt.subplots(1, len(emails), figsize=(9, 3.6), sharey=True)
    for axis, email in zip(axes, emails, strict=True):
        curve = next(r for r in email["learners"] if r["learner"] == learner)["curve"]
        share, extra = (100 * v for v in curve["share"]), [1000 * v for v in curve["extra"]]
        axis.plot(
            [0, 100], [0, extra[-1]], color=MUTED, lw=1.5, ls=(0, (6, 4)), label="random order"
        )
        axis.plot(list(share), extra, color=BLUE, lw=2, label=f"{learner} model's order")
        axis.set_title(f"{email['email']} email", loc="left", color=INK)
        axis.set_xlabel("customers emailed, best first (%)")
        axis.set_xlim(0, 100)
        axis.set_ylim(bottom=0)
    axes[0].set_ylabel("extra visits per 1,000 customers")
    axes[0].legend(frameon=False, loc="upper left")
    figure.tight_layout()
    return figure


def _cost(targeting: dict):
    reference, best = targeting["reference"], "best email per customer"
    cost = [row["cost"] for row in targeting["by_cost"]]
    figure, axis = plt.subplots(figsize=(7.5, 3.8))
    axis.axhline(0, color=MUTED, lw=1)
    for name, color in ((reference, ORANGE), (best, BLUE)):
        rows = [row[name] for row in targeting["by_cost"]]
        low, high = zip(*(r["ci"] for r in rows), strict=True)
        axis.fill_between(cost, low, high, color=color, alpha=0.12, lw=0)
        axis.plot(cost, [r["profit"] for r in rows], color=color, lw=2, label=name)
    axis.set_xlabel("cost per email ($)")
    axis.set_ylabel("profit per 1,000 customers ($)")
    axis.set_xlim(cost[0], cost[-1])
    axis.legend(frameon=False, loc="upper right")
    figure.tight_layout()
    return figure
