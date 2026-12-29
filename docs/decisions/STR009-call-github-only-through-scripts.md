---
id: STR009
status: accepted
date: 2026-12-25
scope:
  - .agents/skills/**
  - .claude/agents/**
  - packages/stream/pr_actions.py
  - packages/stream/run.py
tags: [github, scripts, reliability, security]
---

# Call GitHub only through scripts

## Context

The skills gave agents `gh` commands to run. One that hung held up a review for
nine minutes, and nothing tried again after a passing fault. Each agent also put
its own arguments together, so a rule such as never approving a PR rested on it
following the instructions.

## Decision

A skill never runs `gh` itself. [`pr.py`](../../packages/stream/pr_actions.py)
and the other scripts do, with a time limit on each call. They try again only
where a second try does no harm.

A test fails if a skill or agent definition names a `gh` command to run.

## Consequences

- A fault is handled in one place, with tests.
- The scripts can't approve a PR, request changes, merge one or turn on
  auto-merge. An agent that ignores the skill can still run `gh`, so the
  repository's rules are what hold a merge back.
- What's posted once, such as a comment, isn't simply tried again after a time
  limit, as it may have gone through. `pr.py review` looks for it first. Other
  commands say to look.
- A new kind of call needs a change to a script.

## Rejected alternatives

- A time limit around `gh` in each instruction: macOS has no `timeout` command,
  and each agent would still have to get it right.
