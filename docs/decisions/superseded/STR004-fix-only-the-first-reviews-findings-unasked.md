---
id: STR004
status: superseded
date: 2026-12-24
scope:
  - .agents/skills/implement-change/**
  - .agents/skills/address-findings/**
tags: [review, autonomy, security, untrusted-input]
---

# Fix only the first review's own findings without being asked

## Context

The findings of a PR's first review had to be asked for each time, including
obvious ones. Fixing them unasked means nobody has seen them before something
acts on them, and others can comment on a PR.

## Decision

`implement-change` runs `address-findings` on the first review of a PR that it
opened. Unattended, that fixes only the clear findings of that review, and asks
about those that need a decision. Any other comment or reply waits for the user,
whoever wrote it.

## Consequences

- Obvious problems are fixed before you look at the PR.
- Reviews and fixes don't loop, as findings from later reviews are left until
  you ask.
- A review that you start yourself is left for you to act on.

## Rejected alternatives

- Wait to be asked every time: slow for obvious fixes.
- Also fix comments from owners, members and collaborators: nobody has seen
  them.
