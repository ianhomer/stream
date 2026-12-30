---
id: STR011
status: not-needed
date: 2026-12-26
scope:
  - packages/stream/pr_setup.py
  - .agents/skills/review-pr/**
tags: [review, security, untrusted-input]
---

# Judge a PR by the rules on the default branch

This choice still holds, but never needed a record. Its rule and reason are now
in [review-trust](../../specs/active/review-trust.md).

## Context

A rule taken from the PR could loosen what it's judged by. Only `REVIEW.md` came
from the default branch. Other guides could come from the PR or the current
checkout, and an exemption record from a base branch that wasn't merged.

## Decision

A review takes every rule it judges by, exemption records included, from the
default branch on `origin`.
[`pr_setup.py`](../../../packages/stream/pr_setup.py) prints `AGENTS.md` and
`REVIEW.md` from there, and the review reads the other guides and records from
there.

Where the default branch has no copy of a guide, the PR's copy may add to what's
checked, never relax it. The review says that it's the PR's own.

## Consequences

- A change to a rule takes effect only once merged.
- On a stacked PR, an unmerged base's exemption record doesn't count yet. The
  breach is a finding unless the PR's description marks it.
- The script can't know every guide, so reading the others from the default
  branch rests on the reviewer following the skill.
- The reviewer may still have the checkout's `AGENTS.md` in its context.

## Rejected alternatives

- Read guides from the PR's base branch: nobody may have reviewed it.
