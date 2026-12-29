---
id: STR021
status: superseded
date: 2026-12-27
scope:
  - .agents/skills/stream/**
  - .agents/skills/address-findings/**
tags: [review, autonomy, untrusted-input]
---

# Continuing a PR fixes the findings of every review the agent's account posted

## Context

[STR008](../STR008-fix-the-findings-of-reviews-the-agent-starts.md) fixes
unasked only the findings of reviews the agent started. A new session asked to
continue a PR can't tell which those were.

## Decision

"continue pr" fixes, unasked, the clear findings of every review that
`review-pr` posted from the agent's account on that PR. Any other comment is
listed and asked about. STR008 stands for everything else.

## Consequences

- A PR can be carried on from any session.
- It includes a review you asked for yourself, which STR008 leaves to you.
- Where the agent signs in as you, only the form of a review tells it from your
  own comments.

## Rejected alternatives

- Only this session's reviews: a new session fixes nothing until told.
- Act on owners' comments too: nobody may have seen them.
