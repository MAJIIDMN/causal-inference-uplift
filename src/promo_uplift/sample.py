"""A synthetic stand-in for the Hillstrom file, so tests and CI need no download.

Same columns and roughly the same rates, but every row is invented. Effects are larger than in the
real experiment, so that 6,000 rows are enough to see them.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.special import expit

COLUMNS = [
    "recency",
    "history_segment",
    "history",
    "mens",
    "womens",
    "zip_code",
    "newbie",
    "channel",
    "segment",
    "visit",
    "conversion",
    "spend",
]
HISTORY_BANDS = {
    "1) $0 - $100": 100,
    "2) $100 - $200": 200,
    "3) $200 - $350": 350,
    "4) $350 - $500": 500,
    "5) $500 - $750": 750,
    "6) $750 - $1,000": 1000,
    "7) $1,000 +": np.inf,
}


def make_sample(rows: int = 6000, seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    recency = rng.integers(1, 13, rows)
    history = np.round(np.clip(rng.lognormal(5.0, 1.0, rows), 29.99, 3500), 2)
    mens = rng.binomial(1, 0.5, rows)
    # Every customer bought from at least one of the two lines.
    womens = np.where(mens == 1, rng.binomial(1, 0.2, rows), 1)
    newbie = rng.binomial(1, 0.5, rows)
    arm = rng.choice(["No E-Mail", "Mens E-Mail", "Womens E-Mail"], rows)

    base = expit(-1.6 - 0.08 * recency + 0.0006 * history - 0.5 * newbie)
    lift = np.select([arm == "Mens E-Mail", arm == "Womens E-Mail"], [0.12, 0.02 + 0.16 * womens])
    visit = rng.binomial(1, np.clip(base + lift, 0, 1))
    conversion = visit * rng.binomial(1, 0.12, rows)
    spend = np.round(conversion * np.clip(rng.lognormal(4.3, 0.8, rows), 29.99, 499), 2)
    return pd.DataFrame(
        {
            "recency": recency,
            "history_segment": np.array(list(HISTORY_BANDS))[
                np.searchsorted(list(HISTORY_BANDS.values()), history)
            ],
            "history": history,
            "mens": mens,
            "womens": womens,
            "zip_code": rng.choice(["Rural", "Surburban", "Urban"], rows, p=[0.15, 0.45, 0.4]),
            "newbie": newbie,
            "channel": rng.choice(["Multichannel", "Phone", "Web"], rows, p=[0.12, 0.44, 0.44]),
            "segment": arm,
            "visit": visit,
            "conversion": conversion,
            "spend": spend,
        }
    )[COLUMNS]
