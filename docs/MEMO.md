# Memo: who should get the next email?

**To:** head of marketing. **Subject:** results of the two-email test, and what to do next.

*Written as if for the retailer. The experiment is [public data from 2008](../data/README.md).*

## Decision

**Send the men's email to every customer who bought in the last year.** Do not pay for a targeting system for this campaign. It would not have earned more.

## What we saw

We split 64,000 customers at random: a third got the men's email, a third the women's email, and a third got nothing. We then counted what they did for two weeks.

- Without an email, 10.6% visited the site. With the men's email, 18.3% did: 7.7 points more. The women's email added 4.5 points.
- Purchases rose from 0.57% to 1.25% of customers with the men's email.

## What it is worth

An email is assumed to cost $0.10, including the customers it annoys. An extra visit is assumed to be worth $3.00. Both are our assumptions, so please check them with finance.

| Plan, per 1,000 customers | Profit (95% interval) |
|---|---|
| Men's email to everyone | $128 ($101 to $156) |
| Women's email to everyone | $38 ($11 to $64) |
| Best email for each customer, against men's to everyone | -$7 (-$24 to $10) |

The first plan returns 128% on the cost of the emails. Measured in dollars actually spent, at a 30% margin, it earned $131 ($46 to $216) per 1,000 customers.

A model can tell who responds to the women's email: mostly those who bought women's products before. It cannot do that for the men's email, which works about equally well on everyone. So there is nobody to leave out.

## Risks

- **The cost per email decides this.** The plan breaks even at $0.23 per email. Above that, send nothing: even with the best email for each customer, 1,000 customers earned -$15 (-$34 to $4) at $0.25 an email.
- **The test covers two weeks.** It does not show whether customers tire of repeated emails or unsubscribe later.
- **The data is from 2008.** Repeat the test before you rely on these numbers today.

## What to test next

1. Men's email against a new version, with 13,791 customers per group. That is enough to detect a 10% change in the rate of people who visit without an email.
2. In every campaign, keep a random group without email. We simulated a campaign sent mostly to the best customers, where the email truly added visits from 4.5% of them. A plain comparison said 9.9%. When the main reason for choosing customers was not recorded, even the best method said 7.7%.
