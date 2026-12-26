---
id: STR017
status: accepted
date: 2026-12-26
scope:
  - .agents/skills/check/**
  - .agents/skills/stream-healthcheck/**
tags: [skills, check, github, portability]
---

# Check the setup for these skills on its own

## Context

`check` judged a repository's own guardrails, testing and voice, and also
whether GitHub was set up for these skills. The second only matters where you
use them.

## Decision

`check` is for any repository. The
[`stream-healthcheck`](../../.agents/skills/stream-healthcheck/SKILL.md) skill
alone checks that a repository is set up for these skills.

## Consequences

- `/check` no longer reports GitHub settings, a default branch that needs
  nothing to merge included. You ask `/stream-healthcheck` for those.
- `stream-healthcheck` shares the rules and remediation of `check`, so copying
  it alone leaves broken links.
- `install.py` has to be run again to link it.

## Rejected alternatives

- Keep GitHub settings as an aspect of `check`: it ties `check` to these skills.
