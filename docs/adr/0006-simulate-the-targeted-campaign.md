# 0006. Write the targeted campaign as visible formulas

Status: accepted, 2026-12-22

## Context

Part B needs a campaign that was not randomised and whose true effect is known. causalkit's `semi_synthetic` dataset learns the outcome with a linear model and targets by that same prediction, so linear estimators are right by construction. It also cannot hide a confounder from the analyst.

## Options

- Use `semi_synthetic`.
- Remove rows from the experiment until the arms differ.
- A project dataset with written-out targeting and visit formulas.

## Decision

The `campaign_log` dataset takes 20,000 real customers and draws the email and the visit from formulas in one file. The targeting rule has thresholds and an interaction. To hide a confounder, a scenario leaves it out of the schema.

## Consequences

- Propensity and effect are known for every customer.
- The formulas are invented. The size of the bias shows what can happen, not what happens in a real campaign.
