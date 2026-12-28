---
id: STR030
status: accepted
date: 2026-12-28
scope:
  - .agents/skills/**
  - GUARDRAILS.md
  - packages/stream/**
supersedes: STR006
tags: [merge, approval, autonomy, auto-merge]
---

# Leave auto-merge and merging to the user

## Context

`stream` turned on auto-merge for the PRs it opened, so what merged rested on
the repository's rules alone. Where they required nothing, a PR could merge
before anyone had seen it. Turning it on by hand is safer, and adds little
friction.

## Decision

Every PR is opened with auto-merge off. The user turns it on, or merges, on each
one. No skill or script does either, even when asked.

Auto-merge is otherwise not this repository's concern. No script turns it on or
off or reports whether it's on, and the healthcheck doesn't ask for a repository
to allow it. The user may still click it in GitHub.

Skills never approve a PR or bypass the owner's checks, as
[G2](../../GUARDRAILS.md#g2-a-person-or-the-owners-safeguards-decide-what-merges)
says. `review-pr` sets a `review` status, which an owner can require.

## Consequences

- Nothing merges until a person has acted on that PR.
- Each PR needs a click, including in a repository whose rules would hold it
  back anyway.
- Once the user turns it on, a PR may merge before its review, or a follow-up,
  unless the rules hold it back. Stopping that is for the user.
- What's needed from the user may say to merge a PR that they've already set to
  auto-merge.

## Rejected alternatives

- Keep turning it off, reporting it and recommending that it's allowed: each is
  code and instruction to maintain for a choice that's the user's.

- Keep turning it on only where the user asks: a PR that's already open would
  still need a command that turns it on, or the request would have to come
  before the PR.
- Turn it on where the repository's rules require an approval and the `review`
  status: an agent's change would still merge without a step for that PR.
