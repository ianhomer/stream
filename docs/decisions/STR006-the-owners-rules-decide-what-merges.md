---
id: STR006
status: accepted
date: 2026-12-24
scope:
  - .agents/skills/**
  - GUARDRAILS.md
tags: [merge, approval, autonomy, auto-merge]
---

# Turn on auto-merge and leave the repository's rules to decide what merges

## Context

An approved PR with passing checks should merge without a further step. The
skills run in other people's repositories, whose owners choose different
safeguards.

## Decision

`implement-change` turns on auto-merge for the PRs it opens against the default
branch, without checking the repository's rules first. Skills never approve a PR
or bypass the owner's checks, as
[G2](../../GUARDRAILS.md#g2-a-person-or-the-owners-safeguards-decide-what-merges)
says. `review-pr` sets a `review` status, which an owner can require.

## Consequences

- The repository's owner is responsible for the checks that hold a merge back.
- Where nothing is required, a PR may merge at once.
- An approved PR whose checks pass ships, even while further changes to it are
  being made, such as fixes for findings. A change that misses the merge goes in
  a new PR. So `address-findings` leaves auto-merge on while it fixes findings.
  `implement-change` may still hold a merge back, for a follow-up you ask for or
  while an earlier review is running.
- Where stale approvals aren't dismissed, commits pushed after an approval can
  merge without anyone seeing them.
- Where an approval is required but the `review` status isn't, a PR can merge
  while its review is still running or has open findings.
- `/check stream` recommends rules that make this safe.

## Rejected alternatives

- Turn on auto-merge only where the rules require an approval, dismiss stale
  approvals and require the `review` status: a repository's permission policy
  may allow merging without them.
