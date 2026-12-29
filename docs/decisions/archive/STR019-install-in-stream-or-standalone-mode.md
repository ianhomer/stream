---
id: STR019
status: not-needed
date: 2026-12-27
scope:
  - install.py
  - packages/stream/install.py
tags: [install, skills, autonomy]
---

# Install in stream or standalone mode

This choice still holds, but never needed a record. Its reason is now in
[`install.py`](../../../packages/stream/install.py).

## Context

Some want a change taken to a ready PR, and some want to take each step
themselves. The second meant deleting a link by hand, which the next install
added back.

## Decision

`install.py --mode` takes `stream`, the default, or `standalone`. Standalone
installs everything but the `stream` skill, and removes a link to it that this
clone made.

## Consequences

- In standalone mode no step leads to another.
- The mode isn't remembered, so a later run without it installs `stream`.
- Switching removes a link, though only one to this clone's `stream`.

## Rejected alternatives

- Remember the mode: it needs state kept outside the links.
