---
id: STR003
status: accepted
date: 2026-12-24
scope:
  - packages/**
  - "**/*.py"
  - "**/*.sh"
tags: [python, testing, dependencies]
---

# Write scripts in Python, with libraries where they add value

## Context

The scripts behind the skills were shell, and nothing tested them.

## Decision

Logic goes in modules in `packages/stream/`, with unit tests in
`packages/tests/`. A script anywhere else only calls it.

The modules run on macOS and Linux with the Python in
[`.python-version-min`](../../.python-version-min) or later. CI tests on that
version and on the latest one, in
[`.python-version`](../../.python-version).

The modules MAY use a third-party library where it adds value. Pin it as
[G4](../../GUARDRAILS.md#g4-dependencies-are-pinned-and-listed-in-one-place)
says.

The minimum is the lowest Python version that has not reached end of life, so
that you don't need the newest one.

## Consequences

- The scripts can be unit tested.
- No script uses a third-party library yet, and nothing installs one for them.
  `install.py` installs no packages, and scripts run with whichever `python3` is
  on your `PATH`.
- The change that adds the first library also has to add:
  - a hash-pinned manifest for what scripts need, listed in G4
  - an environment, such as a virtual one, that `install.py` installs it into
  - a way for scripts and tests to use that environment, from worktrees too
  - a way for a cherry-picked skill to get the manifest and environment, as
    [G7](../../GUARDRAILS.md#g7-the-change-review-and-findings-skills-stand-alone)
    lets it take only some folders
  - a CI step that installs it before the tests
- You need the minimum Python version or later on your machine.
- The code can't use syntax or standard library features newer than the minimum.

## Rejected alternatives

- Shell scripts: hard to test.
- Only the standard library: it rules out libraries that have value.
- Requiring the latest Python: many machines don't have it yet.
