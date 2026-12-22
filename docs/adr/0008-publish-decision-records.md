# 0008. Keep decision records in docs/adr

Status: accepted, 2026-12-22

## Context

The build skill used for this project treats decision records as private process notes. The project plan asks for them in the repository.

## Options

- Keep them out of git.
- Publish them in `docs/adr/`.

## Decision

Publish them. A reader who questions the $3.00 or the missing forest can find the reason.

## Consequences

- The skill's own check reports these files. That finding is expected.
