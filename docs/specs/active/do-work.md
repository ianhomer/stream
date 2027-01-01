---
id: do-work
status: active
date: 2026-12-30
scope:
  - .agents/skills/address-findings/**
  - .agents/skills/check/SKILL.md
  - .agents/skills/common/remediation.md
  - .agents/skills/implement-change/**
  - .agents/skills/stream/SKILL.md
  - .agents/skills/stream/picked.md
tags: [picked, changes, priority, security, pull-request, skills]
---

# Do the work worth doing

## Need

A repository often has more worth doing than a user has time to choose and
describe. The user wants to ask for work, and have it picked and done.

## Requirements

- The user can ask for a number of the following, and get them in atomic pull
  requests:
  - small fixes
  - the changes most worth making
  - ways to get the same result for less
  - security fixes
- Of those, only the ones that are within the guardrails, accepted decisions and
  agreed specs, and need no decision from the user first, are done. The user is
  told which were passed over, and why.
- Recording progress in an agreed spec isn't changing it. Changing what it asks
  for, dropping work included, is.
- The user can ask for a number of changes without saying what kind. They get
  those with the highest priority of all that checking finds, on the same terms.
- What qualifies is never loosened to reach the number asked for, and the user
  is told when they get fewer.
- A pull request for a security fix picked in either way doesn't disclose a
  secret. Nor does it disclose a vulnerability that others could use in a
  repository they can read.
- The user can ask for a point from a check to be fixed. Where
  [guidelines](guidelines.md) allows, they can instead say that it's fine as it
  is. That changes the rule, or records one of the repository's own.
- Either choice is recorded in a pull request, so that it isn't lost. A change
  to a provider setting is still the owner's to make, and the user is told what
  to change.

## Out of scope

- Finding and reporting what's worth doing, which
  [health checks](health-checks.md) covers. They never change the repository.
  Work asked for here does, in pull requests.

## Success

The user asks for a number of changes and gets pull requests for work worth
doing, without choosing or describing each one. They know what was left for them
to decide, and why.
