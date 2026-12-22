# 0007. Commit the results of the real run, and check the memo against them

Status: accepted, 2026-12-22

## Context

The real file may not be redistributed and the full run takes about eleven minutes, so CI cannot reproduce the numbers in the README and the memo.

## Options

- Quote numbers in prose only.
- Commit the aggregated results.

## Decision

`reports/hillstrom/` holds the Markdown and JSON of the real run. `make memo-numbers` rebuilds each number in the memo from the JSON and fails when the memo differs. A test does the same in CI.

## Consequences

- The files hold averages and curves, never a customer row.
- Whoever changes the analysis has to rerun it and update the memo.
