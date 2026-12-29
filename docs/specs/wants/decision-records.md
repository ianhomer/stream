---
id: decision-records
status: want
date: 2026-12-25
scope:
  - docs/decisions/**
  - AGENTS.md
  - .agents/skills/**
  - packages/stream/lint.py
tags: [decisions, skills, check]
---

# Let recorded decisions guide changes

## Need

The reasons behind a choice are lost once the conversation ends, so an agent can
undo it or solve the same problem another way. As the code moves on, some
records stop being true, and an agent follows them just as faithfully.

## Requirements

- A choice needs a record where all of these hold:
  - it guides later changes, beyond the one that makes it
  - there was a reasonable alternative
  - neither the code nor a guide already shows why
- A default, a log level or a small behaviour change never needs one.
- A choice that needs a record gets it in the pull request that makes it.
- Where a choice that needs a record has none, that's pointed out. In a review,
  it's a **RECOMMEND** finding, open until the choice is recorded or you decline
  the finding.
- A decision is accepted when the pull request that records it is approved and
  merged.
- A change is made with the decisions that cover it, and a review says where it
  goes against an accepted one. That's a **RECOMMEND** finding, so it's open
  until one of these:
  - the change is fixed
  - you decline the finding
  - the decision is changed, and that's merged
- A change is judged by the decisions on the default branch, so that it can't
  loosen the one it's judged by. A decision that the change adds or replaces is
  under review with it.
- A repository's `AGENTS.md` says where its decisions are, and the skills look
  there. A review reads that from the default branch too.
- For any part of the repository, you can find the decisions that cover it.
- Each record says enough to act on: what we do, and why. An agent judges
  whether it does.
- A record is vague where two people could follow it differently.
- `/check alignment` shows which accepted decisions are vague, incomplete, out
  of date or in conflict, with a suggestion for putting each right. You decide
  what to do, and whether the record or the code is wrong.
- In this repository, `make lint` fails where a record's front matter is wrong,
  a link in it is broken, or a `scope` path of an accepted decision matches no
  file.
- A replaced or retired decision is no longer followed, and is still there to
  read.
- A repository without decision records works as it does now.

## Out of scope

- A record for every choice.
- Requiring a repository to keep decision records.
- Rewriting records unasked.
- Linting the records of other repositories.

## Success

An agent new to the repository can tell from its records what to do and why. Out
of date records don't mislead it.

## Prerequisites

- [G1](../../../GUARDRAILS.md#g1-stay-within-the-intent) covers recording
  decisions and keeping to them, which needs its own pull request.

## Work

1. **Decision guide:** the [decision log](../../decisions/README.md) also
   covers:
   - which choices to record
   - when a decision is accepted
   - when a record says enough to act on
   - how to find the decisions for a part of the repository
   - what to do with one that's retired and not replaced
2. **Linting records:** `make lint` also checks front matter and `scope` paths,
   as it already checks links.
   [STR003](../../decisions/STR003-write-scripts-in-python.md) has a `scope` of
   `**/*.sh`, which matches no file, so fix that or allow for it.
3. **Making a change:** `implement-change` finds the decisions that cover the
   change, keeps to them, and records a choice that needs it.
4. **Reviewing a change:** `review-pr` finds the accepted decisions that cover
   the change. It raises a finding where the change goes against one, or makes a
   choice that needs a record and has none.
5. **Checking records:** `/check alignment` also finds vague and incomplete
   records. It reports a choice as unrecorded only where it needs a record.
