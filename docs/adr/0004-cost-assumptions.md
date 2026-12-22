# 0004. Assume $0.10 per email and $3.00 per visit, and vary the cost

Status: accepted, 2026-12-22

## Context

The experiment records visits, purchases and dollars, but no costs or margins. Fewer than 1 customer in 100 bought, so dollars are too noisy to train on or to compare plans with.

## Options

- Optimise spend directly.
- Optimise visits with an assumed value per visit.

## Decision

Use visits. An extra visit came with about $10 of extra spend for either email. At an assumed 30% margin that is $3.00. The $0.10 covers sending, creative work and the cost of customers who unsubscribe. I fixed both values before looking at any plan's profit.

## Consequences

- The report reprices every plan at costs from $0 to $0.50, so a reader can use their own number.
- The report also prices each plan with the dollars customers spent. Those intervals are wide.
- The $10 comes from the same experiment, so it is not independent evidence.
