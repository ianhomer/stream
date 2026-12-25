---
id: repository-checks
status: active
date: 2026-12-25
tags: [check, guardrails, testing, voice, github]
---

# Know whether a repository is set up well

## Need

Working quickly with agents relies on a repository that states its limits, can
be tested and is configured to hold back what isn't ready. It is hard to tell by
eye what is missing.

## Requirements

- One command reports on the repository, in whole or one aspect at a time.
- It covers the guardrails, testing, voice and GitHub settings.
- Checking changes nothing.
- A failure is told apart from a recommendation, and nothing unchecked is
  reported as passing.
- Each point can be referred to by name.
- A point that is fixed or accepted is recorded in the repository, so that it is
  not raised again.

## Out of scope

- Changing GitHub settings, which are the user's to change.
- Reviewing a particular change.

## Success

After acting on the report, a repository passes it, and stays passing without
the same points coming back.
