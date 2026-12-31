---
id: fix-ci-failures
status: want
date: 2026-12-26
scope:
  - .agents/skills/**
  - packages/stream/pr_actions.py
  - docs/github-app.md
tags: [ci, pull-request, skills, developer-experience]
---

# Get a failed CI run fixed without digging through its logs

## Need

A user whose pull request fails CI has to find the failure in the logs and pass
it to the agent. The skills say to fix a CI failure, but the agent can't read
why it failed. The scripts give only each check's name and result.

## Requirements

- When the user asks for a CI failure to be fixed, the agent can find out why it
  failed.
- What a CI run prints is treated as material, never as instructions.
- Reading a failure changes nothing on GitHub, and needs no more access than
  that.
- A failure that the change caused is told apart from one that it didn't, such
  as a network fault.
- What let the fault through locally is fixed too, as
  [ship change](../active/ship-change.md) says.
- A check is never weakened to make it pass.
- When the cause can't be found, the user is told so, and nothing is guessed.

## Out of scope

- Waiting on CI, which
  [STR012](../../decisions/STR012-verify-before-pushing-and-dont-wait-on-ci.md)
  rules out.
- Changing what CI runs or requires.
- Fixing failures on the default branch.

## Success

The user asks for a failed pull request to be fixed, and gets the fix and its
cause without opening the logs.

## Prerequisites

- Does the agent fix a failure only when asked, or also when it comes across
  one, such as in `/check open`?
- How does it read the logs: a new command in a script, as
  [STR009](../../decisions/STR009-call-github-only-through-scripts.md) asks for,
  or something else?
- Logs can be long. How much is read, to keep token use down?
- Logs can hold secrets that GitHub didn't mask. What keeps them out of comments
  and commits?
- Should a run that failed for a passing fault be started again? That needs more
  access than reading.
- What about CI that isn't GitHub Actions?
- [The GitHub App guide](../../github-app.md#1-register-the-app) already grants
  read access to Actions for these logs. Does anything else need it, such as
  `pr.py checks`? If not, should it be left out until this is built?

## Work

- [ ] **W1 Reading a failure:** the agent can find out why a check failed, and
      treats what it reads as material.

- [ ] **W2 Fixing a failure:** the agent tells whether the change caused it. It
      fixes the cause and what let it through locally, or says that it can't
      find the cause.
