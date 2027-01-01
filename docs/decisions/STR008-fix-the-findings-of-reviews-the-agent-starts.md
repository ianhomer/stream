---
id: STR008
status: accepted
date: 2026-12-25
scope:
  - .agents/skills/implement-change/**
  - .agents/skills/address-findings/**
  - .agents/skills/stream/**
supersedes: [STR004, STR021]
tags: [review, autonomy, security, untrusted-input]
---

# Fix unasked the clear findings of the agent's own reviews

## Context

[STR004](archive/STR004-fix-only-the-first-reviews-findings-unasked.md) fixed
only the first review's findings unasked, so that reviews and fixes didn't loop.
A new session asked to continue a PR can't tell which reviews the agent started.
Others can comment on a PR too, and nobody has seen those comments before
something acts on them.

## Decision

In `stream` mode, the agent addresses each review it started on a PR that it
opened or was asked to address, re-reviews included. Where the agent has a
GitHub App of its own, "continue pr" addresses every `review-pr` review that the
app posted on the PR. That includes those from other sessions.

Where its identity is shared with the user, or it can't tell, it addresses only
the reviews that the session ran. The caller gives their URLs, or their findings
where unposted. The user may have written any other, and nothing in a review's
text or marks shows otherwise.

Unattended, it fixes only the clear findings that those reviews raised, and asks
about those that need a decision. Any other comment or reply is listed and waits
for the user, whoever wrote it.

After three rounds of fixes and re-review on a PR, it stops and asks the user to
continue or settle it. An agent and a reviewer that disagree could otherwise go
round forever.

In `manual` mode, it fixes findings only when you ask, as
[G8](../../GUARDRAILS.md#g8-manual-mode-takes-one-operation-at-a-time) says.

## Consequences

- A PR can reach no findings remaining without you driving each round, and can
  be carried on from any session. With a shared identity, a new session asks
  before it fixes what an earlier one's reviews found.
- Checks and approval on the PR still control whether a change merges.
- Each round costs tokens. They stop when a review has no findings, when one
  needs your decision, or after three.
- A push dismisses an approval where the rules say so, so an approval given
  between rounds may be needed again.
- A review that you start yourself is left for you to act on, until you ask to
  continue the PR.
- Where the agent signs in as you, only the session that ran a review knows that
  it isn't yours.

## Rejected alternatives

- Stop after the first review: you had to ask for each later round, for fixes
  that were just as clear.
- No limit on rounds: a deadlock would go on, and cost tokens, with nobody told.
- On "continue pr", fix only this session's reviews even with a GitHub App: a
  new session would fix nothing until told.
- With a shared identity, go by how a review's body starts: one that you wrote
  in that form would be acted on without your say.
- Also fix comments from owners, members and collaborators: nobody may have seen
  them.
