# If the campaign had not been randomised

Simulated campaigns on real customers, 100 per scenario. The email truly raises the visit rate by 4.5% on average.

Bias of each estimator, and in brackets how often its 95% interval held the truth:

| scenario | naive | regression | ipw | aipw |
| --- | --- | --- | --- | --- |
| recorded | 0.0541 (0%) | 0.0111 (42%) | 0.0049 (88%) | 0.0019 (94%) |
| linear | 0.0541 (0%) | 0.0111 (42%) | 0.0076 (73%) | 0.0121 (45%) |
| strong | 0.0854 (0%) | 0.0195 (15%) | 0.0207 (21%) | 0.0074 (78%) |
| hidden | 0.0541 (0%) | 0.0346 (0%) | 0.0333 (0%) | 0.0322 (0%) |

- **recorded**: Every confounder is recorded, and the models are flexible enough to find the rule.
- **linear**: Every confounder is recorded, but the models are linear and the targeting rule is not.
- **strong**: As recorded, but the best customers are almost always emailed, so few are left to compare.
- **hidden**: As recorded, but nobody wrote down recency, the main reason for the pick.

## recorded: one campaign in detail

| estimator | effect | 95% interval | holds the truth |
| --- | --- | --- | --- |
| naive | 9.53% | 8.53% to 10.54% | no |
| regression | 4.95% | 3.91% to 5.98% | yes |
| ipw | 4.43% | 3.33% to 5.53% | yes |
| aipw | 4.05% | 2.98% to 5.12% | yes |

Overlap: after weighting, control 12,107 customers worth 9,773; treated 7,893 customers worth 6,122. 0.0% of propensities were clipped.

Sensitivity: E-value of `aipw` 2.05 (1.84 for the interval). Robustness value 6.7%. Estimate of the linear regression after a hidden confounder as strong as:

| confounder | effect left |
| --- | --- |
| 1x recency | 2.29% |
| 1x history | 4.56% |
| 1x channel | 4.85% |

## linear: one campaign in detail

| estimator | effect | 95% interval | holds the truth |
| --- | --- | --- | --- |
| naive | 9.53% | 8.53% to 10.54% | no |
| regression | 4.95% | 3.91% to 5.98% | yes |
| ipw | 4.60% | 3.52% to 5.69% | yes |
| aipw | 4.94% | 3.85% to 6.03% | yes |

Overlap: after weighting, control 12,107 customers worth 9,604; treated 7,893 customers worth 5,898. 0.0% of propensities were clipped.

Sensitivity: E-value of `aipw` 2.28 (2.06 for the interval). Robustness value 6.7%. Estimate of the linear regression after a hidden confounder as strong as:

| confounder | effect left |
| --- | --- |
| 1x recency | 2.29% |
| 1x history | 4.56% |
| 1x channel | 4.85% |

## strong: one campaign in detail

| estimator | effect | 95% interval | holds the truth |
| --- | --- | --- | --- |
| naive | 12.65% | 11.64% to 13.66% | no |
| regression | 5.64% | 4.38% to 6.89% | yes |
| ipw | 5.61% | 4.08% to 7.13% | yes |
| aipw | 4.27% | 2.91% to 5.62% | yes |

Overlap: after weighting, control 11,999 customers worth 5,196; treated 8,001 customers worth 3,183. 0.0% of propensities were clipped.

Sensitivity: E-value of `aipw` 2.13 (1.85 for the interval). Robustness value 6.8%. Estimate of the linear regression after a hidden confounder as strong as:

| confounder | effect left |
| --- | --- |
| 1x recency | -2.14% |
| 1x history | 5.02% |
| 1x channel | 5.52% |

## hidden: one campaign in detail

| estimator | effect | 95% interval | holds the truth |
| --- | --- | --- | --- |
| naive | 9.53% | 8.53% to 10.54% | no |
| regression | 7.41% | 6.39% to 8.43% | no |
| ipw | 7.29% | 6.26% to 8.32% | no |
| aipw | 7.12% | 6.10% to 8.14% | no |

Overlap: after weighting, control 12,107 customers worth 11,195; treated 7,893 customers worth 6,990. 0.0% of propensities were clipped.

Sensitivity: E-value of `aipw` 2.83 (2.61 for the interval). Robustness value 10.0%. Estimate of the linear regression after a hidden confounder as strong as:

| confounder | effect left |
| --- | --- |
| 1x history | 6.45% |
| 1x channel | 7.26% |
| 1x newbie | 7.35% |
