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

A developer's repository often has more worth doing than they have time to
choose and describe. They want to ask for work, and have it picked and done.

## Requirements

- You can ask for a number of the following, and get them in atomic pull
  requests:
  - small fixes
  - the changes most worth making
  - ways to get the same result for less
  - security fixes
- Of those, only the ones that are within the guardrails, accepted decisions and
  agreed specs, and need no decision from you first, are done. You're told which
  were passed over, and why.
- You can ask for a number of changes without saying what kind. You get those
  with the highest priority of all that checking finds, on the same terms.
- What qualifies is never loosened to reach the number you asked for, and you're
  told when you get fewer.
- A pull request for a security fix picked in either way doesn't disclose a
  secret. Nor does it disclose a vulnerability that others could use in a
  repository they can read.
- You can ask for a point from a check to be fixed or, where
  [guidelines](guidelines.md) allows, say that it's fine as it is. Either is
  recorded in a pull request, so that it isn't lost. A change to a provider
  setting is still yours to make, and you're told what to change.

## Out of scope

- Finding and reporting what's worth doing, which
  [health checks](health-checks.md) covers. They never change the repository.
  Work asked for here does, in pull requests.

## Success

You ask for a number of changes and get pull requests for work worth doing,
without choosing or describing each one. You know what was left for you to
decide, and why.
