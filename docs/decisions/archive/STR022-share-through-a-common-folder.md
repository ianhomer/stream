---
id: STR022
status: not-needed
date: 2026-12-27
scope:
  - .agents/skills/**
tags: [skills, portability]
---

# Skills share through a common folder beside them

This choice still holds, but never needed a record. Its reason is now in
[G7](../../../GUARDRAILS.md#g7-the-change-review-and-findings-skills-stand-alone)
and [`install.py`](../../../packages/stream/install.py).

## Context

G7 has the change, review and findings skills work without each other, sharing
only through a common folder or `packages/stream`. They linked to each other's
pages and ran each other's scripts.

## Decision

What more than one skill uses is in `.agents/skills/common/`, a folder with no
`SKILL.md`. A test fails if one of the three names another, or links outside its
own folder and `common`.

## Consequences

- One of the three, with `common` and `packages/stream`, has what it needs.
- `install.py` links `common` like a skill, so an existing install has to run it
  again.
- `check` and `stream` use `common` too, and have to be taken with it.

## Rejected alternatives

- `.agents/common/`: a path from an installed skill to it depends on whether the
  link to the skill is followed first.
- A copy of each shared file in each skill: the copies would drift apart.
