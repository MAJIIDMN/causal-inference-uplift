# 0005. Name the targeting learner in the config, before the run

Status: accepted, 2026-12-22

## Context

Choosing the learner with the best held-out Qini and then quoting its profit on the same customers overstates the profit.

## Options

- Pick the best learner on the held-out half.
- Add a third split for the choice.
- Name one learner in advance.

## Decision

The plans use the DR-learner. It works with known assignment chances, and its scores are the ones Part B relies on. All learners are still reported.

## Consequences

- No multiple-choice bonus in the profit numbers.
- The X-learner has a slightly higher Qini on the women's email. The plans do not use it.
- Twenty more random halves show that the conclusion does not depend on one split.
