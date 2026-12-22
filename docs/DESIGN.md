# Design

## Problem

A retailer sent two emails and wants to know whether they worked and who should get the next one. Two things make this easy to get wrong. A model that predicts who will visit also finds customers who would have visited anyway. And most campaigns are not randomised, so the customers who got the email differ from those who did not before anything is sent.

This project answers the question on a real randomised test. It then repeats the estimation on a campaign that was not randomised, where the true effect is known, to show which methods recover it and when none does.

## Goals

- One command per question, from the raw file to a report with intervals.
- Every plan is priced on customers the models did not see, and compared with the best simple plan.
- Every estimator in Part B is scored against a known effect, over many simulated campaigns.
- Tests and CI run offline, without the original data.

## Non-goals

- New statistical methods. Those belong in [causalkit](https://github.com/MAJIIDMN/causalkit).
- Scoring new customers in production. The output is a decision and its evidence.
- Finding confounders automatically. The graph below is an assumption made by hand.

## Architecture

```mermaid
flowchart TB
  RAW[(data/raw/hillstrom.csv<br/>64,000 customers)] --> STUDY
  SAMPLE[(data/sample/hillstrom.csv<br/>invented, for CI)] --> STUDY
  STUDY[study.py<br/>config and three arms]
  STUDY --> AB[ab.py<br/>effects, sample ratio,<br/>balance, power]
  STUDY --> UP[uplift.py<br/>fit on one half,<br/>rank the other]
  UP --> TG[targeting.py<br/>plans and their profit]
  RAW -- covariates only --> LOG[campaign_log.py<br/>targeted email,<br/>known effect]
  LOG --> OBS[observational.py<br/>four scenarios]
  AB --> REP[report.py]
  UP --> REP
  TG --> REP
  OBS --> REP
  REP --> OUT[(reports/hillstrom/<br/>Markdown and JSON)]
  OUT --> MEMO[memo.py<br/>checks docs/MEMO.md]
  OUT --> FIG[figures.py]
  KIT[[causalkit<br/>learners, estimators,<br/>metrics, sensitivity]] -.-> AB & UP & OBS
```

| Module | Interface | What it hides |
|---|---|---|
| `study.py` | `load_study(path)`, `Study.load()`, `Customers.pair(email, outcome, against)` | Arm labels, the arm check, and turning three arms into causalkit's two-arm data |
| `ab.py` | `analyse_ab(customers)` | Nine comparisons, the Holm adjustment, the three-arm sample ratio check, sizes for the next test |
| `uplift.py` | `fit_split(customers, seed)`, `evaluate_uplift(split)` | The stratified split, cross-fitting, one model per email and learner |
| `targeting.py` | `plans(split, costs)`, `price(plans, scores, costs, reference)`, `repeat_splits(customers, n)` | Doubly robust scores, paired intervals, repricing at other costs |
| `campaign_log.py` | causalkit dataset `campaign_log` | The targeting rule, visit rate and effect formulas |
| `observational.py` | `run_scenarios(configs, seeds)` | One detailed run and many simulated ones per scenario |
| `memo.py` | `memo_numbers(results)`, `missing_from(memo, numbers)` | Where each quoted number comes from |

`campaign_log` registers with causalkit through `plugins:`, so causalkit's own commands also run on the files in `configs/observational/`.

## Data flow

### Part A: the randomised test

1. `study.py` reads the CSV and refuses it if the arms differ from the config.
2. `ab.py` compares each email with no email, and the emails with each other, on visits, purchases and dollars.
3. `uplift.py` splits the customers in half, stratified by arm and visit. Each learner is fitted per email on the first half and predicts an effect for each customer in the second.
4. `targeting.py` turns the predictions into plans. A plan gives each customer a chance of landing in each arm.
5. Each held-out customer gets one score per arm: the predicted outcome, plus three times the prediction error if the customer was in that arm. A plan earns the average score it picks, times the value of a visit, minus the emails.
6. Steps 3 to 5 repeat on 20 other random halves.

### Part B: the campaign that was not randomised

```mermaid
flowchart LR
  R[recency] --> T[email sent]
  H[history] --> T
  C[channel] --> T
  R --> Y[visit]
  H --> Y
  C --> Y
  Z[zip_code] --> Y
  N[newbie] --> Y
  T --> Y
  W[womens] -. changes the effect .-> Y
```

Three covariates cause both the email and the visit: `recency`, `history` and `channel`. Those are the confounders. Comparing emailed with other customers mixes their influence into the effect. `zip_code` and `newbie` affect visits only; adjusting for them narrows the interval. `mens` affects nothing. `conversion` and `spend` come after the email, so using them as covariates would remove part of the effect; the config refuses outcomes as covariates.

| Scenario | What changes | Question |
|---|---|---|
| `recorded` | Nothing: all confounders recorded, boosted models | Does adjustment work when its assumptions hold? |
| `linear` | Linear and logistic models | Does it survive models that miss the shape of the rule? |
| `strong` | Targeting is 2.5 times as strong | What if almost all good customers got the email? |
| `hidden` | `recency` is not in the data | What if the main reason was never written down? |

## Key decisions

| Decision | Record |
|---|---|
| Generic methods come from causalkit, pinned by tag | [0001](adr/0001-build-on-causalkit.md) |
| No causal forest in the first version | [0002](adr/0002-no-causal-forest.md) |
| Plans are priced with three-arm doubly robust scores | [0003](adr/0003-price-plans-with-three-arm-scores.md) |
| $0.10 per email and $3.00 per visit are assumptions | [0004](adr/0004-cost-assumptions.md) |
| The learner is named before the run | [0005](adr/0005-fix-the-learner-before-the-run.md) |
| Part B's campaign is written as visible formulas | [0006](adr/0006-simulate-the-targeted-campaign.md) |
| Real results are committed, and the memo is checked against them | [0007](adr/0007-commit-results.md) |
| Decision records are public | [0008](adr/0008-publish-decision-records.md) |

## Failure modes

| What goes wrong | What happens |
|---|---|
| Broken randomisation or lost rows | A chi-square test over all three arms; the report opens with a warning |
| Changed or intercepted download | Refused, because the hash differs. Nothing is written |
| An unknown arm in the file | Error that lists the arms found and the arms expected |
| An outcome listed as a covariate | The config is refused |
| The models rank no better than chance | Qini intervals include 0, and the plan table shows the lost profit |
| The value of a visit is wrong | Each plan is also priced in dollars spent. The user has to supply a better value |
| A hidden confounder in real observational data | Not detectable. The sensitivity section says how strong it would have to be |
| The memo quotes an old number | `make memo-numbers` and a test fail |

## Testing

- **Known truth.** Over 200 simulated three-arm experiments, at least 90% of the intervals for the difference between two plans must hold the true value, with a useless outcome model on purpose.
- **Worked examples.** Rates, intervals, Holm's adjustment and the profit of a plan are compared with values computed by hand.
- **Planted effects.** In the sample the women's email works mainly on buyers of women's products. The learners must find that, and a random order must not.
- **Both directions.** With all confounders recorded, adjustment must remove most of the bias. With `recency` hidden, it must fail.
- **Drift.** The committed sample must equal the output of its generator, and the memo must match the committed results.

CI runs lint, the tests and all three parts on the sample.

## At a larger scale

- **More customers.** The largest table here is 64,000 rows. For tens of millions, compute the A/B numbers in the warehouse from sums per arm, and train the learners on a sample.
- **More emails.** Pricing works for any number of arms, but each arm's share shrinks and the scores get noisier. With ten emails, model them together instead of one by one.
- **Repeated campaigns.** Keep a random share of customers without email each time. Without it the next campaign is Part B, not Part A.
- **Customers seen more than once.** Rows are treated as independent. Repeated customers need clustered errors and splits that keep each customer in one half.
- **Private data.** The reports hold averages only. With real customers, check the size of the smallest group before sharing them.
