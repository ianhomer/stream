---
id: STR028
status: superseded
date: 2026-12-27
scope:
  - .agents/skills/stream/healthcheck.md
tags: [github, ruleset, merge, auto-merge, healthcheck]
---

# Don't require branches to be up to date before merging

## Context

The healthcheck
[recommends](../../../.agents/skills/stream/healthcheck.md#what-is-checked) the
ruleset setting "Require branches to be up to date before merging", so that two
PRs can't break the default branch together. Whether it is on is the repository
owner's decision, and the stream flow works either way.

With it on, a PR that falls behind waits until someone updates its branch, which
auto-merge doesn't do. The new head commit has no `review` status, so the PR
needs another review, and stale approvals are dismissed. The cost grows with the
number of open PRs.

## Decision

This record replaces one rule of the healthcheck for this repository: the
recommended setting "Require branches to be up to date before merging", under
[What is checked](../../../.agents/skills/stream/healthcheck.md#what-is-checked).

Instead, this repository doesn't require branches to be up to date before
merging. A PR that is behind `main` MAY merge once it meets the other rules.

The healthcheck still recommends the setting for other repositories.

## Consequences

- A PR that falls behind `main` can merge without another update or review.
- Two PRs that each pass can break `main` together. We accept that risk, and fix
  it when it happens.
- `check stream` doesn't raise a tip for the setting being off here.

## Rejected alternatives

- Require branches to be up to date: it costs an update and another review for
  each PR that falls behind.
