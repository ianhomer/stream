---
id: STR008
status: accepted
date: 2026-12-25
scope:
  - .agents/skills/implement-change/**
  - .agents/skills/address-findings/**
  - .agents/skills/stream/**
supersedes: STR004
tags: [review, autonomy, security, untrusted-input]
---

# Fix the clear findings of every review the agent starts, without being asked

## Context

[STR004](superseded/STR004-fix-only-the-first-reviews-findings-unasked.md) fixed
only the first review's findings unasked, so that reviews and fixes didn't loop.
Stopping there is too soon, as later findings are often just as clear. Whether a
change merges is controlled by the checks and approval on its pull request, but
an agent and a reviewer that disagree could go round forever.

Others can still comment on a PR, and nobody has seen those comments before
something acts on them.

## Decision

The agent addresses each review it started on a PR that it opened or was asked
to address, re-reviews included. Unattended, it fixes only the clear findings
that those reviews raised, and asks about those that need a decision. Any other
comment or reply waits for the user, whoever wrote it.

After three rounds of fixes and re-review on a PR, it stops and asks the user,
who can tell it to go on or settle a deadlock.

## Consequences

- A PR can reach no findings remaining without you driving each round.
- Each round costs tokens. They stop when a review has no findings, when one
  needs your decision, or after three.
- A push dismisses an approval where the rules say so, so an approval given
  between rounds may be needed again.
- A review that you start yourself is left for you to act on.

## Rejected alternatives

- Stop after the first review: you had to ask for each later round, for fixes
  that were just as clear.
- No limit on rounds: a deadlock would go on, and cost tokens, with nobody told.
- Also fix comments from owners, members and collaborators: nobody has seen
  them.
