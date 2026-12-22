# Did this promotion really work?

Did an email campaign work, and who should get the next one? A real experiment, plus checks against a known truth.

[![ci](https://github.com/MAJIIDMN/causal-inference-uplift/actions/workflows/ci.yml/badge.svg)](https://github.com/MAJIIDMN/causal-inference-uplift/actions/workflows/ci.yml)
![python](https://img.shields.io/badge/python-3.11%2B-blue)
![license](https://img.shields.io/badge/license-MIT-green)

[Executive memo](docs/MEMO.md) · [Results](#results) · [Quick start](#quick-start) · [How it works](#how-it-works) · [Limitations](#limitations) · [Design](docs/DESIGN.md)

![Two charts of extra visits per 1,000 customers against the share of customers emailed. For the men's email the model's order follows the random line. For the women's email it is clearly above it.](docs/images/qini.png)

A retailer sent 64,000 customers a men's email, a women's email or nothing, at random. Both emails worked, and the men's email worked better. A model can find the customers who respond to the women's email, but not those who respond to the men's, because that one works about equally well on everybody. **No plan earned more than the simplest one: send the men's email to all.** Choosing the best email for each customer did not beat it.

## Why

Two mistakes are common when a team judges a campaign:

- **Targeting the customers most likely to buy.** Many of them would have bought anyway. An uplift model ranks customers by how much the email changes what they do.
- **Comparing customers who got the email with those who did not.** If marketing chose the recipients, this measures the choice as well as the email. The [simulated campaign](#what-if-nobody-had-randomised) below shows by how much.

The statistical methods come from [causalkit](https://github.com/MAJIIDMN/causalkit) v0.1.0. This repository adds the study: the three-arm analysis, the pricing of plans that mix emails, and a simulated campaign with a known effect.

## Quick start

You need Python 3.11 or newer, [uv](https://docs.astral.sh/uv/), `make` and an SSH key with read access to `MAJIIDMN/causalkit`, which is private for now.

```bash
git clone git@github.com:MAJIIDMN/causal-inference-uplift.git
cd causal-inference-uplift
make setup
make data ab
```

`make data` downloads the experiment (4 MB). `make ab` prints the first results table below and writes it to `reports/hillstrom/ab.md`.

Without network access, `make smoke` runs all three parts on a small invented sample instead.

## Results

All numbers come from the commands named here. The full output is in [reports/hillstrom/](reports/hillstrom/).

### Did the emails work?

From `make ab`. The three groups are the size they should be (p = 0.90) and look alike before the email.

| Outcome | Email | No email | With email | Difference (95% interval) | Lift | p |
| --- | --- | --- | --- | --- | --- | --- |
| Visited the site | men's | 10.62% | 18.28% | 7.66 points (7.00 to 8.32) | 72% | < 0.001 |
| Visited the site | women's | 10.62% | 15.14% | 4.52 points (3.89 to 5.16) | 43% | < 0.001 |
| Bought | men's | 0.57% | 1.25% | 0.68 points (0.50 to 0.86) | 119% | < 0.001 |
| Bought | women's | 0.57% | 0.88% | 0.31 points (0.15 to 0.47) | 54% | < 0.001 |
| Spend per customer | men's | $0.65 | $1.42 | $0.77 ($0.49 to $1.05) | 118% | < 0.001 |
| Spend per customer | women's | $0.65 | $1.08 | $0.42 ($0.17 to $0.68) | 65% | 0.002 |

P-values are adjusted for all nine comparisons in the report.

### Can a model tell who responds?

From `make uplift`. Models learn on 32,000 customers and are judged on the other 32,000. Qini is 0 for a random order.

| Email | Model | Qini | AUUC | Effect in the top 30% |
| --- | --- | --- | --- | --- |
| men's | Random order | -0.0011 (-0.0025 to 0.0000) | 0.0364 | 7.3% |
| men's | T-learner | 0.0001 (-0.0011 to 0.0014) | 0.0385 | 7.8% |
| men's | X-learner | -0.0002 (-0.0014 to 0.0012) | 0.0380 | 7.9% |
| men's | DR-learner | -0.0003 (-0.0013 to 0.0012) | 0.0378 | 7.3% |
| women's | Random order | -0.0008 (-0.0022 to 0.0004) | 0.0210 | 3.7% |
| women's | T-learner | 0.0026 (0.0012 to 0.0038) | 0.0278 | 7.1% |
| women's | X-learner | 0.0027 (0.0013 to 0.0039) | 0.0281 | 6.8% |
| women's | DR-learner | 0.0025 (0.0012 to 0.0038) | 0.0277 | 6.7% |

Brackets are 95% bootstrap intervals. On 20 other random halves, every model's Qini for the women's email was above 0 each time. For the men's email, the models did no better than the random order.

### Which plan earns most?

Also from `make uplift`, per 1,000 customers. An email costs $0.10 and an extra visit is worth $3.00. [Both are assumptions](docs/adr/0004-cost-assumptions.md).

| Plan | Contacted | Extra visits | Cost | Profit (95% interval) | ROI | Against men's to all |
| --- | --- | --- | --- | --- | --- | --- |
| Men's email to all | 100% | 76 | $100 | $128 ($101 to $156) | 128% |  |
| Women's email to all | 100% | 46 | $100 | $38 ($11 to $64) | 38% | -$91 (-$120 to -$61) |
| Men's email to a random 30% | 30% | 23 | $30 | $39 ($30 to $47) | 128% | -$90 (-$109 to -$70) |
| Men's email to the model's top 30% | 30% | 22 | $30 | $35 ($18 to $51) | 115% | -$94 (-$116 to -$72) |
| Men's email where it pays | 93% | 70 | $93 | $117 ($90 to $143) | 126% | -$12 (-$20 to -$4) |
| Women's email to a random 30% | 30% | 14 | $30 | $11 ($3 to $19) | 38% | -$117 (-$143 to -$92) |
| Women's email to the model's top 30% | 30% | 21 | $30 | $32 ($17 to $47) | 105% | -$97 (-$126 to -$68) |
| Women's email where it pays | 53% | 34 | $53 | $48 ($29 to $68) | 92% | -$80 (-$109 to -$51) |
| Best email per customer | 95% | 72 | $95 | $122 ($95 to $149) | 128% | -$7 (-$24 to $10) |

"Where it pays" contacts the customers whose predicted effect is worth more than the email costs. "Best email per customer" picks the more valuable of the two emails, or none.

With a budget for 30% of customers, the model helps with the women's email ($32 against $11) and not with the men's.

![Profit per 1,000 customers against the cost per email. Sending the men's email to all and choosing the best email per customer earn about the same up to 23 cents, where both reach zero. Beyond that, sending to all loses money and the other plan stays slightly below zero.](docs/images/cost.png)

If an email costs more than about $0.23, no plan here earns money. The per-customer plan then loses less only because it contacts fewer people.

### What if nobody had randomised?

From `make observational`: 100 simulated campaigns per row, each with 20,000 of the real customers. Marketing prefers recent buyers and big spenders. The true effect is 4.5 percentage points. Each cell shows the bias in points and how often the 95% interval contained the truth.

| Campaign | Naive | Regression | IPW | Doubly robust |
| --- | --- | --- | --- | --- |
| All reasons recorded | +5.4 (0%) | +1.1 (42%) | +0.5 (88%) | +0.2 (94%) |
| Same, with linear models | +5.4 (0%) | +1.1 (42%) | +0.8 (73%) | +1.2 (45%) |
| Stronger targeting | +8.5 (0%) | +2.0 (15%) | +2.1 (21%) | +0.7 (78%) |
| Recency not recorded | +5.4 (0%) | +3.5 (0%) | +3.3 (0%) | +3.2 (0%) |

- The plain comparison more than doubles the effect.
- The doubly robust method recovers it when every reason for the choice is recorded and the models are flexible. Its intervals then hold the truth 94% of the time.
- With linear models or very strong targeting, its intervals are wrong more often than they claim.
- When nobody recorded recency, no method works, and each one is confident about it.

Sensitivity analysis does not reveal the missing column. In one simulated campaign the robustness value was 10.0% with recency missing and 6.7% with it present, so the wrong estimate looked sturdier. What helps is a comparison with a known cause: a hidden confounder as strong as recency would move the regression estimate from 4.9% to 2.3%.

## How it works

```mermaid
flowchart LR
  D[(64,000 customers,<br/>three random groups)] --> AB[A/B analysis<br/>effect, sample ratio,<br/>power]
  D --> H[split in half]
  H -->|learn| M[uplift models<br/>T, X, DR]
  M -->|predict| P[plans<br/>who gets which email]
  H -->|judge| P
  P --> R[profit against<br/>one email for all]
  D -->|covariates only| S[simulated campaign<br/>known effect]
  S --> E[naive, regression,<br/>IPW, doubly robust]
  E --> B[bias and coverage]
```

In the simulated campaign, three covariates cause both the email and the visit. They are the confounders:

```mermaid
flowchart LR
  R[recency] --> T[email sent]
  H[history] --> T
  C[channel] --> T
  R & H & C --> Y[visit]
  T --> Y
```

[docs/DESIGN.md](docs/DESIGN.md) has the full graph, the module interfaces and the failure modes. [docs/adr/](docs/adr/) records why things are the way they are.

## Usage

### Use your own costs

```bash
uv run promo uplift -c configs/hillstrom.yaml -o targeting.costs.cost_per_contact=0.02 -o targeting.costs.value_per_outcome=1.5 -o output_dir=runs
```

### Analyse your own test

Copy [configs/hillstrom.yaml](configs/hillstrom.yaml) and change the file path, the arm labels, the outcomes and the covariates. The groups must be of equal planned size.

> [!IMPORTANT]
> List only covariates measured before the email. A column the email can change hides part of the effect, and no check can detect it.

### Change the simulated campaign

```bash
uv run promo observational configs/observational/hidden.yaml --seeds 20 --out runs/mine -o dataset.selection=0.5
```

`selection` sets how strongly marketing prefers its favourite customers; 0 is a random campaign.

### All commands

| Command | What it does | Time on 2 vCPUs |
|---|---|---|
| `make data` | Download the experiment and check its hash | seconds |
| `make ab` | A/B analysis | seconds |
| `make uplift` | Uplift models, plans, 20 repeated splits | about 2 minutes |
| `make observational` | Four scenarios, `SEEDS=100` campaigns each | about 9 minutes |
| `make memo-numbers` | Check each number in the memo against the results | seconds |
| `make figures` | Redraw the charts (installs matplotlib) | seconds |
| `make smoke` | All three parts on the sample, offline | under a minute |

## Data

Kevin Hillstrom's email experiment from 2008: customers who had bought in the last twelve months. The file has no license text, so this repository downloads it and does not include it. [data/README.md](data/README.md) lists the source, the columns and the terms. The committed sample is invented.

## Limitations

- **The costs are assumed.** The experiment has none. When plans are priced with dollars spent instead of visits, the intervals are too wide to rank them.
- **Two weeks, one campaign, 2008.** Nothing here measures unsubscribes, fatigue or today's customers.
- **The models were trained on visits.** Too few customers bought to learn who buys because of an email.
- **The simulated campaign's formulas are invented.** They show how a method fails, not how large the bias is in a real campaign.
- **Intervals treat the fitted models as fixed.** The 20 repeated splits show the rest of the variation, but they share customers.
- **No causal forest yet.** [The common implementation](docs/adr/0002-no-causal-forest.md) brings 13 packages and an older scikit-learn.

## Development

```bash
make lint test    # ruff and pytest
make hooks        # pre-commit hooks
```

CI runs lint, the tests and `make smoke`. Pull requests from forks are skipped while causalkit is private. Report bugs in [GitHub issues](https://github.com/MAJIIDMN/causal-inference-uplift/issues).

## Roadmap

- [x] A/B analysis, uplift models, targeting plans, simulated campaign, executive memo
- [ ] What-if page for stakeholders: move the costs, see the plan
- [ ] CUPED, to narrow the A/B intervals with past behaviour
- [ ] Causal forest next to the meta-learners
- [ ] Criteo's uplift data, with millions of rows
- [ ] Difference-in-differences for campaigns launched by region

## License

[MIT](LICENSE) for the code. The Hillstrom data has its own terms, see [data/README.md](data/README.md).
