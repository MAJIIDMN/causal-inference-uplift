# A/B analysis: hillstrom

64,000 customers: none 21,306, mens 21,307, womens 21,387. The arm sizes fit an equal split (chi-square p = 0.90). Largest standardised difference in a covariate: mens 0.014 (`zip_code=Rural`); womens 0.009 (`mens`); below 0.1 counts as balanced.

| outcome | email | without | with | difference (95% interval) | lift | adjusted p | detectable |
| --- | --- | --- | --- | --- | --- | --- | --- |
| visit | mens | 10.62% | 18.28% | 7.66% (7.00% to 8.32%) | 72.1% | < 0.001 | 0.84% |
| visit | womens | 10.62% | 15.14% | 4.52% (3.89% to 5.16%) | 42.6% | < 0.001 | 0.84% |
| visit | mens vs womens | 15.14% | 18.28% | 3.14% (2.43% to 3.84%) | 20.7% | < 0.001 | 0.97% |
| conversion | mens | 0.57% | 1.25% | 0.68% (0.50% to 0.86%) | 118.8% | < 0.001 | 0.20% |
| conversion | womens | 0.57% | 0.88% | 0.31% (0.15% to 0.47%) | 54.3% | < 0.001 | 0.20% |
| conversion | mens vs womens | 0.88% | 1.25% | 0.37% (0.17% to 0.56%) | 41.8% | < 0.001 | 0.25% |
| spend | mens | 0.65 | 1.42 | 0.77 (0.49 to 1.05) | 117.9% | < 0.001 | 0.31 |
| spend | womens | 0.65 | 1.08 | 0.42 (0.17 to 0.68) | 65.0% | 0.002 | 0.31 |
| spend | mens vs womens | 1.08 | 1.42 | 0.35 (0.03 to 0.66) | 32.1% | 0.030 | 0.41 |

"Without" is no email, or the second email in an email-vs-email row. Differences in rates are percentage points; other outcomes are averages per customer. P-values are Holm-adjusted over all rows. "Detectable" is the true difference this test finds 80% of the time.

## Size of the next test

Customers per arm to find a relative lift 80% of the time at the 5% level:

| outcome | rate without email | lift to find | per arm |
| --- | --- | --- | --- |
| visit | 10.62% | 10% | 13,791 |
| visit | 10.62% | 20% | 3,588 |
| visit | 10.62% | 50% | 638 |
| conversion | 0.57% | 10% | 286,118 |
| conversion | 0.57% | 20% | 74,911 |
| conversion | 0.57% | 50% | 13,606 |
