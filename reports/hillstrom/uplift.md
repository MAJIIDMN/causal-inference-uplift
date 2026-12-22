# Uplift and targeting: hillstrom

Fitted on 32,000 customers, judged on 32,000 others. Outcome: `visit`.

## Can the models rank customers?

### mens email (21,307 held-out customers)

| learner | qini | qini_normalized | auuc | uplift_at_k(k=0.3) |
| --- | --- | --- | --- | --- |
| random | -0.0011 (-0.0025 to 0.0000) | -0.0159 (-0.0370 to 0.0003) | 0.0364 (0.0307 to 0.0427) | 0.0733 (0.0547 to 0.0892) |
| t | 0.0001 (-0.0011 to 0.0014) | 0.0021 (-0.0173 to 0.0216) | 0.0385 (0.0327 to 0.0443) | 0.0780 (0.0592 to 0.0950) |
| x | -0.0002 (-0.0014 to 0.0012) | -0.0024 (-0.0214 to 0.0185) | 0.0380 (0.0321 to 0.0438) | 0.0789 (0.0590 to 0.0956) |
| dr | -0.0003 (-0.0013 to 0.0012) | -0.0040 (-0.0203 to 0.0173) | 0.0378 (0.0324 to 0.0441) | 0.0728 (0.0541 to 0.0913) |

### womens email (21,346 held-out customers)

| learner | qini | qini_normalized | auuc | uplift_at_k(k=0.3) |
| --- | --- | --- | --- | --- |
| random | -0.0008 (-0.0022 to 0.0004) | -0.0138 (-0.0356 to 0.0072) | 0.0210 (0.0164 to 0.0258) | 0.0374 (0.0227 to 0.0525) |
| t | 0.0026 (0.0012 to 0.0038) | 0.0428 (0.0205 to 0.0640) | 0.0278 (0.0236 to 0.0321) | 0.0707 (0.0555 to 0.0854) |
| x | 0.0027 (0.0013 to 0.0039) | 0.0450 (0.0215 to 0.0658) | 0.0281 (0.0239 to 0.0328) | 0.0684 (0.0531 to 0.0843) |
| dr | 0.0025 (0.0012 to 0.0038) | 0.0419 (0.0192 to 0.0651) | 0.0277 (0.0233 to 0.0320) | 0.0672 (0.0522 to 0.0835) |

Qini 0 is a random order. AUUC of a random order is half the average effect. Brackets are 95% bootstrap intervals over the held-out customers.

## What each plan earns

Per 1,000 customers, against contacting nobody. An email costs $0.10 and one more `visit` is worth $3.00; both are assumptions. Predictions come from the `dr` learner.

| plan | contacted | extra outcomes | cost | profit (95% interval) | ROI | against mens to all | profit from spend |
| --- | --- | --- | --- | --- | --- | --- | --- |
| mens to all | 100.0% | 76.2 | $100 | $128 ($101 to $156) | 128% | $0 ($0 to $0) | $70 (-$45 to $185) |
| womens to all | 100.0% | 45.9 | $100 | $38 ($11 to $64) | 38% | -$91 (-$120 to -$61) | $64 (-$57 to $184) |
| mens to a random 30% | 30.0% | 22.8 | $30 | $39 ($30 to $47) | 128% | -$90 (-$109 to -$70) | $21 (-$13 to $56) |
| mens to the top 30% | 30.0% | 21.5 | $30 | $35 ($18 to $51) | 115% | -$94 (-$116 to -$72) | $18 (-$62 to $98) |
| mens where it pays | 92.6% | 69.7 | $93 | $117 ($90 to $143) | 126% | -$12 (-$20 to -$4) | $45 (-$66 to $156) |
| womens to a random 30% | 30.0% | 13.8 | $30 | $11 ($3 to $19) | 38% | -$117 (-$143 to -$92) | $19 (-$17 to $55) |
| womens to the top 30% | 30.0% | 20.5 | $30 | $32 ($17 to $47) | 105% | -$97 (-$126 to -$68) | $14 (-$49 to $77) |
| womens where it pays | 52.7% | 33.7 | $53 | $48 ($29 to $68) | 92% | -$80 (-$109 to -$51) | $45 (-$41 to $131) |
| best email per customer | 94.9% | 72.1 | $95 | $122 ($95 to $149) | 128% | -$7 (-$24 to $10) | $107 (-$12 to $225) |

"Profit from spend" prices the same plans with the dollars customers spent, at a 30% margin, instead of a value per visit.

Best email per customer: none 5.1%, mens 68.7%, womens 26.2%.

## If an email cost more

Contacting nobody earns $0, so a plan below that should not be sent at all.

| cost per email | mens to all | best email per customer | 95% interval | contacted | difference |
| --- | --- | --- | --- | --- | --- |
| $0.00 | $228 | $228 | $201 to $256 | 99.7% | $0 (-$16 to $16) |
| $0.05 | $178 | $177 | $150 to $205 | 98.7% | -$1 (-$17 to $15) |
| $0.10 | $128 | $122 | $95 to $149 | 94.9% | -$7 (-$24 to $10) |
| $0.15 | $78 | $66 | $40 to $91 | 83.7% | -$13 (-$32 to $6) |
| $0.20 | $28 | $14 | -$9 to $37 | 65.5% | -$14 (-$35 to $7) |
| $0.25 | -$22 | -$15 | -$34 to $4 | 42.0% | $6 (-$17 to $30) |
| $0.30 | -$72 | -$20 | -$35 to -$4 | 26.4% | $52 ($27 to $76) |
| $0.40 | -$172 | -$14 | -$24 to -$4 | 9.8% | $157 ($131 to $184) |
| $0.50 | -$272 | -$8 | -$15 to -$1 | 4.3% | $263 ($236 to $290) |

## The same analysis on 20 other random halves

Best single email in the training half: mens 20, womens 0. The halves share customers, so the range below is not a confidence interval.

| email | learner | mean Qini | range | above 0 |
| --- | --- | --- | --- | --- |
| mens | random | 0.0003 | -0.0011 to 0.0019 | 70% |
| mens | t | 0.0003 | -0.0005 to 0.0013 | 65% |
| mens | x | 0.0003 | -0.0006 to 0.0019 | 70% |
| mens | dr | 0.0004 | -0.0003 to 0.0014 | 80% |
| womens | random | 0.0001 | -0.0017 to 0.0014 | 60% |
| womens | t | 0.0029 | 0.0024 to 0.0034 | 100% |
| womens | x | 0.0034 | 0.0027 to 0.0043 | 100% |
| womens | dr | 0.0031 | 0.0024 to 0.0040 | 100% |

Profit per 1,000 customers against mens to all:

| plan | mean | range | above 0 |
| --- | --- | --- | --- |
| nobody | -$130 | -$132 to -$128 | 0% |
| mens to all | $0 | $0 to $0 | 0% |
| womens to all | -$93 | -$96 to -$90 | 0% |
| mens to a random 30% | -$91 | -$92 to -$89 | 0% |
| mens to the top 30% | -$85 | -$93 to -$74 | 0% |
| mens where it pays | -$12 | -$19 to -$5 | 0% |
| womens to a random 30% | -$119 | -$121 to -$117 | 0% |
| womens to the top 30% | -$95 | -$102 to -$87 | 0% |
| womens where it pays | -$75 | -$83 to -$71 | 0% |
| best email per customer | -$7 | -$16 to $0 | 0% |
