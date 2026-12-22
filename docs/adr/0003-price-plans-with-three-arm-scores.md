# 0003. Price every plan with doubly robust scores over all three arms

Status: accepted, 2026-12-22

## Context

A plan may send the men's email to one customer, the women's to the next and nothing to a third. Comparing treated with control rows inside the chosen group cannot price such a mix, and it gives no interval for the difference between two plans.

## Options

- Two-arm comparisons, one per email.
- Keep only the customers whose random arm matches the plan.
- Give each customer a doubly robust score per arm, then average the scores the plan picks.

## Decision

Doubly robust scores. Each arm had a known chance of one third, so the average is unbiased even when the outcome model is wrong. A test checks this with a useless model over 200 simulated experiments.

## Consequences

- Two plans are compared on the same customers, so the shared noise cancels.
- The outcome models are fitted on the other half of the data.
- The scores rely on the planned split. The sample ratio check has to pass first.
