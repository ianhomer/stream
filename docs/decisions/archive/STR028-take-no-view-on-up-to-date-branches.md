---
id: STR028
status: not-needed
date: 2026-12-27
scope:
  - .agents/skills/stream/healthcheck.md
  - packages/stream/branch_rules.py
tags: [github, ruleset, merge, healthcheck]
---

# Take no view on requiring branches to be up to date

This choice still holds, but never needed a record. Its reason is now in the
[healthcheck](../../../.agents/skills/stream/healthcheck.md#what-is-checked).

## Context

The healthcheck recommended requiring up to date branches, though that's each
owner's choice and the stream flow works either way. Requiring it stops two PRs
that each pass from breaking the default branch together. It also means a PR
that falls behind has to be updated and reviewed again before it can merge.

## Decision

We take no view on whether a repository requires branches to be up to date
before merging. The healthcheck neither checks nor recommends it, in this
repository or any other.

## Consequences

- `check stream` says nothing about the setting, whether it's on or off.
- An owner isn't told that, with it off, two PRs that each pass can break the
  default branch together.

## Rejected alternatives

- Recommend the setting, and record an exception where a repository leaves it
  off. The choice is the owner's, so there's nothing to make an exception from.
- Recommend leaving it off: that's a view too.
