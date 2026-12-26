---
id: STR012
status: accepted
date: 2026-12-26
scope:
  - .agents/skills/implement-change/**
  - .agents/skills/address-findings/**
  - packages/stream/lint.py
tags: [testing, ci, autonomy]
---

# Verify before pushing, and don't wait on CI

## Context

PRs #97 and #100 failed lint in CI. Lint couldn't run locally, though the pinned
tools were on the machine, and both were pushed anyway. Waiting for CI would
have found the faults, but late, and it holds the agent up on every push.

## Decision

Before each push, the skills run enough to be confident that CI will pass, the
selective checks that cover the change where there are any, and don't wait on
CI. CI is the gate that holds a fault back, not where we expect to find one.
When CI fails on something that wasn't caught locally, the local verification is
improved as well as the fault being fixed, never by weakening a check. We aim
for CI never to fail.

## Consequences

- Feedback comes before the push, and no time is spent waiting on CI.
- A check that can't run locally can still fail in CI, and the agent doesn't
  find out by itself. It reports the check, with what would make it run.
- What holds a failure back from merging is the repository's required checks.

## Rejected alternatives

- Run every check before each push: more than is needed for confidence.

- Wait for CI's result when a check couldn't run: slow, and it leaves the local
  verification as weak as it was.
