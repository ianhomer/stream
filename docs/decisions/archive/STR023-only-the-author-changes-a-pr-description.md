---
id: STR023
status: not-needed
date: 2026-12-27
scope:
  - .agents/skills/**
  - packages/stream/pr_actions.py
tags: [pull-request, description, identity, safeguard]
---

# Change only the description of a PR that we opened

This choice still holds, but never needed a record. Its reason is now in
[PR description](../../../.agents/skills/common/pr-description.md#whose-you-may-change).

## Context

A PR's description is its author's account of it, and reviews judge the change
against it. The skills could write over one that another person or agent wrote.

## Decision

The skills change a description only where the account signed in opened the PR.
`pr.py edit` asks GitHub, and refuses otherwise. Where another's is stale, the
skills tell the user what it should say.

## Consequences

- An agent signed in as a GitHub App doesn't change the description of a PR that
  the user opened.
- Agents that share an account are one identity, so this doesn't tell them, or
  their user, apart.
- An exemption that has to go in another's description waits for a person to add
  it.
- A PR's title and base can still be changed.

## Rejected alternatives

- Let the skills change the user's PRs too: the identity that opened the PR is
  what GitHub can show.
- Say so only in the skills: a script holds it whatever a skill says.
