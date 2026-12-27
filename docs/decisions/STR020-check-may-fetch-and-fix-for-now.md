---
id: STR020
status: accepted
date: 2026-12-27
scope:
  - .agents/skills/check/**
  - packages/stream/unfinished.py
tags: [check, guardrails, exemption]
---

# Check may fetch and fix points until that moves out of it

## Context

[G5](../../GUARDRAILS.md) says that `check` changes no state. It runs
`git fetch`, pruning in `check unfinished`, to read what is on `origin`, and it
opens a PR when asked to fix or accept a point.

## Decision

ianhomer, an owner, exempts `check` from G5 for those two things only: fetching
from `origin`, and the fix or record that you ask for after a report.

## Consequences

- Until this ends, a check can update remote-tracking refs.
- It ends when a later change stops `check` fetching and moves fixing into the
  `stream` skill.

## Rejected alternatives

- Allow both for good: a check would not be read-only.
