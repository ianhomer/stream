---
id: decision-records
status: retired
date: 2026-12-25
scope:
  - docs/decisions/**
  - docs/specs/active/repository-checks.md
  - docs/specs/active/review-trust.md
  - AGENTS.md
  - .agents/skills/**
  - packages/stream/decisions.py
  - packages/stream/lint.py
tags: [decisions, skills, check]
---

# Let recorded decisions guide changes

Replaced by [guidelines](../active/guidelines.md).

## Need

The reasons behind a choice are lost once the conversation ends, so an agent can
undo it or solve the same problem another way. Records that are out of date
mislead it, and too many hide those that matter.

Repositories differ in how they keep decision records, and many keep none. The
skills have to fit each one, not bring their own way of working.

## Success

Trying the skills in three kinds of repository shows that:

- **Without records:** no change, review or check asks for one, and an exemption
  goes in the guide that it's from.
- **With its own way:** records are written, corrected, replaced and kept in
  that way.
- **With records but little guidance:** a new session keeps to a decision
  without being told it. Only choices that pass the test get a record. A change
  that makes a record untrue corrects it.
