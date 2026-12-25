---
id: STR008
status: accepted
date: 2026-12-25
scope:
  - .agents/skills/implement-change/**
  - .agents/skills/address-findings/**
supersedes: STR004
tags: [review, autonomy, security, untrusted-input]
---

# Fix the clear findings of every review the agent starts, without being asked

## Context

[STR004](STR004-fix-only-the-first-reviews-findings-unasked.md) fixed only the
first review's findings unasked, so that reviews and fixes didn't loop. That
isn't a limit we want. What controls a change is the checks and approval on its
pull request, which decide whether it merges as a whole.

Others can still comment on a PR, and nobody has seen those comments before
something acts on them.

## Decision

The agent addresses each review it started on a PR that it opened or was asked
to address, re-reviews included. Unattended, it fixes only the clear findings of
that review, and asks about those that need a decision. Any other comment or
reply waits for the user, whoever wrote it.

## Consequences

- A PR can reach no findings remaining without you driving each round.
- Nothing limits the number of rounds, and each one costs tokens. They stop when
  a review has no findings, or one needs your decision.
- A push dismisses an approval where the rules say so, so an approval given
  between rounds may be needed again.
- A review that you start yourself is left for you to act on.

## Rejected alternatives

- Stop after the first review: you had to ask for each later round, for fixes
  that were just as clear.
- Also fix comments from owners, members and collaborators: nobody has seen
  them.
