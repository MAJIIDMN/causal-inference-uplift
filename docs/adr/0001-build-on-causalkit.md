# 0001. Take the generic methods from causalkit, pinned by tag

Status: accepted, 2026-12-22

## Context

Effect estimators, meta-learners, Qini and sensitivity analysis are the same for any campaign. causalkit already has them, with tests against known effects. It handles two arms at a time, and this experiment has three.

## Options

- Copy the code into this repository.
- Extend causalkit to several arms.
- Depend on a causalkit tag and keep the three-arm logic here.

## Decision

Depend on `causalkit` v0.1.0. The study config, the joint sample ratio check, the pricing of plans that mix emails and the campaign simulator live here.

## Consequences

- Installing needs read access to causalkit while that repository is private. CI uses a read-only deploy key and skips pull requests from forks.
- A fix in the methods is made once, in causalkit, and arrives by changing the tag.
