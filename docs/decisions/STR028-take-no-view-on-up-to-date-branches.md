---
id: STR028
status: accepted
date: 2026-12-27
scope:
  - .agents/skills/stream/healthcheck.md
  - packages/stream/branch_rules.py
tags: [github, ruleset, merge, auto-merge, healthcheck]
---

# Take no view on requiring branches to be up to date

## Context

Whether to require branches to be up to date before merging is each repository
owner's decision, and the stream flow works either way. Requiring it stops two
PRs that each pass from breaking the default branch together. It also means a PR
that falls behind has to be updated and reviewed again before it can merge.

The healthcheck recommended the setting, which takes a side on a choice that
isn't stream's to make.

## Decision

Stream takes no view on whether a repository requires branches to be up to date
before merging. The healthcheck neither checks nor recommends it, in this
repository or any other.

## Consequences

- `check stream` says nothing about the setting, whether it is on or off.
- An owner isn't told that, with it off, two PRs that each pass can break the
  default branch together.

## Rejected alternatives

- Recommend the setting, and record an exception in each repository that leaves
  it off: the choice is the owner's, so there is nothing to make an exception
  from.
- Recommend leaving it off: that is a view too.
