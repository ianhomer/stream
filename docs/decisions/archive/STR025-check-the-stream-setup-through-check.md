---
id: STR025
status: not-needed
date: 2026-12-27
scope:
  - .agents/skills/check/**
  - .agents/skills/stream/**
supersedes: STR017
tags: [skills, check, github, portability]
---

# Check the stream setup through check, where stream is installed

This choice still holds, but never needed a record. Its reason is now in
[repository-checks](../../specs/active/repository-checks.md).

## Context

A skill of its own, `stream-healthcheck`, checked the setup for these skills. It
was one more command to remember, beside `check`.

## Decision

The [healthcheck](../../../.agents/skills/stream/healthcheck.md) is a page of
the stream skill, not a skill. `check stream` reads it, and so does a check with
nothing named. Both only where the `stream` skill is installed.

## Consequences

- `/check` reports GitHub settings again, where `stream` is installed.
- In standalone mode there's no check of the install or of GitHub settings, a
  default branch that needs nothing to merge included.
- `check` reads a page of `stream`, but runs no skill.
- An existing install keeps a `stream-healthcheck` link that goes nowhere, until
  it's deleted.

## Rejected alternatives

- Keep a skill of its own: it sits apart from the other checks.
- Define it in `check`: it would be there without `stream`.
- Run it only when named: a plain check would leave out part of what it can
  report.
