---
id: STR016
status: accepted
date: 2026-12-26
scope:
  - .agents/skills/**
tags: [skills, autonomy, portability]
---

# Only the stream skill runs other skills

## Context

`implement-change` turned on auto-merge and started reviews, `address-findings`
started re-reviews, and each pointed at the other. You couldn't take one step
without the ones after it.

## Decision

Each skill does one thing and runs no other skill. The
[`stream`](../../.agents/skills/stream/SKILL.md) skill alone says what follows
what, and holds auto-merge and the limit on rounds.

## Consequences

- Without `stream`, you ask for each step, and nothing turns on auto-merge.
- With it, asking for a change works as before.
- `install.py` has to be run again to link it.
- The agent has to load `stream` before the step it was asked for. That rests on
  the skill's description.
- Skills still share scripts and reference pages, so copying one alone can leave
  broken links.

## Rejected alternatives

- Keep each skill starting the next: you can't take the steps you want alone.
