---
id: change-workflow
status: active
date: 2026-12-25
tags: [pull-request, review, skills, developer-experience]
---

# Ship small, reviewed changes

## Need

A developer working with agents, often on several changes at once, needs each
one to be quick to review, safe to merge and easy to revert, without driving
every step by hand.

## Requirements

- Asking for a change is enough to get a pull request for it.
- Each pull request does one thing, on its own branch.
- Work on one change doesn't disturb another, or the main checkout.
- No work is lost: pushed history isn't rewritten, and uncommitted work isn't
  discarded.
- A pull request can be understood without the conversation that led to it.
- What was checked and what wasn't is reported, and nothing unchecked is
  reported as passing.
- Each change is reviewed against the repository's own guide, unless you ask for
  no review. Whether the review must pass before merging is left to the owner's
  rules.
- A review counts only for the commits it covered.
- Findings are fixed, declined by a user or left open, and none is lost.
- A re-review covers only what is new or still open.
- Reviews and fixes don't loop without you.
- You can see the work in flight, and what needs you.
- A decision that needs a person is asked, not guessed.
- What merges is decided by the repository's owner.

## Out of scope

- Running without a person or the owner's safeguards to decide what merges.
- Approving pull requests.
- Deploying or releasing what is merged.

## Success

You ask for a change and get a reviewed pull request without driving each step,
and are asked only for decisions that are yours. The pull request alone tells
you what changed and why, what was checked and what is still open.
