---
id: current-records
status: want
date: 2026-12-25
tags: [specs, decisions, check]
---

# Keep specs and decisions a true guide

## Need

A repository's owner relies on its specs and decisions to steer agents towards
what is wanted, not only away from what isn't. A record that is vague or missing
gives no direction. As the code moves on, some stop being true, and an agent
follows them just as faithfully.

## Requirements

- For any part of the repository, you can find the records that cover it.
- Each record says enough to act on: what to aim for, and why.
- Where something that guides later changes has no record, that is pointed out.
- You can see which specs and decisions no longer match the repository, or each
  other.
- A record that is missing what its own format asks for is reported.
- Each problem found comes with a suggestion for putting it right.
- A replaced or retired record is no longer followed, and is still there to
  read.
- A spec that has been met can be told apart from one still being built.
- Looking for problems changes nothing. You decide what to do, and whether the
  record or the code is wrong.

## Out of scope

- Proving that the code meets a spec.
- Rewriting records unasked.
- A record for every choice.

## Success

An agent new to the repository can tell from its records what to do and why, and
is not led wrong by an out of date one. You don't have to reread them all to
know that.

**TODO:** is this another aspect of `/check`, as in
[repository checks](../active/repository-checks.md)?

**TODO:** which statuses does a spec need besides `want` and `active`, such as
`met` or `retired`?

**TODO:** can what a script can check, such as front matter, links and `scope`
paths, run in CI?

**TODO:** how do we tell that a record says enough to act on? A script can't, so
it may take an agent's judgement.
