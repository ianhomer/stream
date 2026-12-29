---
id: STR006
status: superseded
date: 2026-12-27
scope:
  - .agents/skills/**
  - GUARDRAILS.md
  - packages/stream/pr_actions.py
tags: [merge, approval, autonomy, auto-merge]
---

# Turn on auto-merge and leave the repository's rules to decide what merges

## Context

An approved PR with passing checks should merge without a further step. The
skills run in other people's repositories, whose owners choose different
safeguards.

## Decision

`stream` turns on auto-merge for the PRs it opens against the default branch,
without checking the repository's rules first. Skills never approve a PR or
bypass the owner's checks, as
[G2](../../../GUARDRAILS.md#g2-a-person-or-the-owners-safeguards-decide-what-merges)
says. `review-pr` sets a `review` status, which an owner can require.

Restricting auto-merge to the point of creation is a safeguard: it's turned on
only as a PR is opened, by `pr.py create --auto-merge`. No command turns it on
for a PR that's already open.

So it's never turned on for one that someone else opened, nor later for one of
ours. Where it wasn't turned on then, or has been turned off, only a person can
turn it on.

Auto-merge squashes where the repository allows that, so that each PR lands as
one commit. Elsewhere it uses the default that GitHub gives: the method last
used by whoever is signed in, or the repository's own.

## Consequences

- The repository's owner is responsible for the checks that hold a merge back.
- Where nothing is required, a PR may merge at once, before its review or any
  follow-up.
- Where turning it on fails, it isn't tried again later.
- An approved PR whose checks pass ships, even while further changes to it are
  being made, such as fixes for findings. A change that misses the merge goes in
  a new PR. So the skills don't turn auto-merge off to wait for them, unless the
  user asks.
- Where stale approvals aren't dismissed, commits pushed after an approval can
  merge without anyone seeing them.
- Where an approval is required but the `review` status isn't, a PR can merge
  while its review is still running or has open findings.
- `/check stream` recommends rules that make this safe.
- A repository that allows squash merging gets it, even where it prefers another
  method.

## Rejected alternatives

- Turn it on once the change is done, or after its review passes: that needs a
  command that works on any open PR.
- Turn on auto-merge only where the rules require an approval, dismiss stale
  approvals and require the `review` status. A repository's permission policy
  may allow merging without them.
