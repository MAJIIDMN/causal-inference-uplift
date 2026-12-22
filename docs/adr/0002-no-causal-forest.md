# 0002. Leave the causal forest out of the first version

Status: accepted, 2026-12-22

## Context

The guideline names a causal forest next to the T-, X- and DR-learners. EconML has the usual implementation.

## Options

- Add EconML as a dependency.
- Add it as an optional extra.
- Leave it out and say so.

## Decision

Leave it out. A dry-run install of EconML 0.17.1 adds 13 packages, among them numba, llvmlite, lightgbm and shap, and replaces scikit-learn 1.10.0 with 1.9.1. Results would then depend on which extra is installed.

## Consequences

- The comparison covers meta-learners on gradient boosting only.
- A forest is on the roadmap. It would be a causalkit learner in a separate environment.
