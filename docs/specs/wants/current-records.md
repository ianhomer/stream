---
id: current-records
status: want
date: 2026-12-25
tags: [specs, decisions, check]
---

# Keep specs and decisions true

## Need

A repository's owner relies on agents following its specs and decisions. As the
code moves on, some stop being true, and an agent follows them just as
faithfully.

## Requirements

- You can see which specs and decisions no longer match the repository, or each
  other.
- A record that is missing what its own format asks for is reported.
- A replaced or retired record is no longer followed, and is still there to
  read.
- A spec that has been met can be told apart from one still being built.
- Finding a mismatch changes nothing. You decide whether the record or the code
  is wrong.

## Out of scope

- Proving that the code meets a spec.
- Rewriting records unasked.

## Success

An agent is not led wrong by an out of date spec or decision, and you don't have
to reread them all to know that.

**TODO:** is this another aspect of `/check`, as in
[repository checks](../active/repository-checks.md)?

**TODO:** which statuses does a spec need besides `want` and `active`, such as
`met` or `retired`?

**TODO:** can what a script can check, such as front matter, links and `scope`
paths, run in CI?
