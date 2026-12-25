---
id: repository-checks
status: active
date: 2026-12-25
tags: [check, guardrails, testing, voice, github]
---

# Know whether a repository is set up well

## Need

A repository's owner who works with agents relies on it stating its limits,
being testable and being configured to hold back what isn't ready. It is hard to
tell by eye what is missing.

## Requirements

- One command reports on the repository, in whole or one aspect at a time.
- It covers the guardrails, testing, voice and GitHub settings.
- Guardrails and voice are judged by the repository's own guides. Testing and
  GitHub settings are judged by the standard that comes with the check.
- The owner or a user can choose not to follow any of these, a guardrail
  included. The choice MUST be recorded: in the pull request if it is for that
  change alone, or in a decision record if it is long standing or wide ranging.
- A choice recorded in a pull request has a prominent section of its own, so
  that the reviewer can't miss it.
- Checking changes nothing.
- One aspect that can't be checked doesn't stop the others.
- A failure is told apart from a recommendation, and nothing unchecked is
  reported as passing.
- Each failure and recommendation says where the problem is and what to change.
- Each point can be referred to by name.
- A point that is fixed, or accepted in a decision record, is not raised again.
  Accepting a point never loosens a guardrail unasked.

## Out of scope

- Changing GitHub settings, which are the user's to change.
- Reviewing a particular change.
- Reporting the work in flight, which [change workflow](change-workflow.md)
  covers.

## Success

After acting on the report, a repository has no failures left, and points that
are fixed, or accepted in a decision record, don't come back.
