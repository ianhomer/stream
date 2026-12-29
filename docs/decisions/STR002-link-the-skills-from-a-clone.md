---
id: STR002
status: accepted
date: 2026-12-24
scope:
  - install.py
  - packages/stream/install.py
tags: [install, skills, agents]
---

# Install by linking to the main checkout of a clone

## Context

We want the skills and agents in every repository, and kept up to date by a
`git pull`, without installing them again. Installing them with shell commands
copied from the README failed when run a second time.

## Decision

[`install.py`](../../install.py) links each skill and agent into `~/.claude`, or
`$CLAUDE_CONFIG_DIR`. It's safe to run again and never replaces what's already
there. In `manual` mode it leaves out the `stream` skill, and removes its own
link to it.

`install.py` refuses to run from a worktree, which holds unmerged work and whose
links would break once removed.

## Consequences

- A `git pull` in the clone updates what's installed.
- The installed skills are whatever the main checkout has checked out, so if
  it's in use, work on this repository happens in a worktree.
- What merges to `main` takes effect in every repository once pulled, so
  [REVIEW.md](../../REVIEW.md) judges changes with that in mind.
- A new skill or agent needs another run, and a removed one leaves its link
  behind.

## Rejected alternatives

- Shell commands to copy from the README: they failed when run again.
