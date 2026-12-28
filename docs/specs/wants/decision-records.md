---
id: decision-records
status: want
date: 2026-12-25
tags: [decisions, skills, check]
---

# Let recorded decisions guide changes

## Need

The reasons behind a choice are lost once the conversation ends, so an agent can
undo it or solve the same problem another way. As the code moves on, some
records stop being true, and an agent follows them just as faithfully.

## Requirements

- A choice that later changes need to know about is recorded in the pull request
  that makes it.
- Only an owner accepts a decision.
- A change is made with the decisions that cover it, and a review says where it
  goes against one.
- A change is judged by the decisions on the default branch, so that it can't
  loosen the one it's judged by. A decision that the change adds or replaces is
  under review with it.
- A repository's `AGENTS.md` says where its decisions are, and the skills look
  there. A review reads that from the default branch too.
- For any part of the repository, you can find the decisions that cover it.
- Each record says enough to act on: what we do, and why.
- Where a choice that guides later changes has no record, that's pointed out.
- You can see which records are incomplete, out of date or in conflict, with a
  suggestion for putting each right. You decide what to do, and whether the
  record or the code is wrong.
- A replaced or retired decision is no longer followed, and is still there to
  read.
- A repository without decision records works as it does now.

## Out of scope

- A record for every choice.
- Requiring a repository to keep decision records.
- Rewriting records unasked.

## Success

An agent new to the repository can tell from its records what to do and why. Out
of date records don't mislead it.

# TODOs

- What makes a choice worth recording?
- How does an owner accept a decision? Should an agent's record stay `proposed`
  until an owner says otherwise, as a repository may
  [let a PR merge](../../decisions/STR030-leave-auto-merge-and-merging-to-the-user.md)
  with no approval?
- [G1](../../../GUARDRAILS.md#g1-stay-within-the-intent) doesn't mention
  decisions. Does the intent need to widen before this is built?
- How do we tell that a record says enough to act on? A script can't, so it may
  take an agent's judgement.
- Is finding out of date records another aspect of `/check`, as in
  [repository checks](../active/repository-checks.md)?
- Can what a script can check, such as front matter, links and `scope` paths,
  run in CI?
