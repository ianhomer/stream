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

# Write scripts in Python, using only the standard library

## Context

The scripts behind the skills were shell, and nothing tested them.

## Decision

Logic goes in modules in `packages/stream/`, with unit tests in
`packages/tests/`. A script anywhere else only calls it. The modules use only
the standard library, and run on macOS and Linux with the Python in
[`.python-version-min`](../../.python-version-min) or later. CI tests on that
version and on the latest one, in
[`.python-version`](../../.python-version).

The minimum is the lowest Python version that has not reached end of life, so
that you don't need the newest one.

## Consequences

- The scripts can be unit tested.
- The scripts need no Python packages. Lint does: `ruff`, pinned in
  [`test/requirements.txt`](../../test/requirements.txt), and `rumdl`, as
  [STR026](STR026-lint-markdown-with-rumdl.md) says.
- You need the minimum Python version or later on your machine.
- The code can't use syntax or standard library features newer than the minimum.

## Rejected alternatives

- Shell scripts: hard to test.
- Requiring the latest Python: many machines don't have it yet.
