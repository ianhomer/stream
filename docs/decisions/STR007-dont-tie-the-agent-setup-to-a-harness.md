---
id: STR007
status: accepted
date: 2026-12-24
scope:
  - agent.py
  - packages/stream/agent.py
  - docs/github-app.md
tags: [agents, harness, github]
---

# Don't start the agent from the GitHub App script

## Context

`agent.py` started Claude Code, so using the GitHub App setup with another agent
meant taking the script apart. Which harness you use is not for this repository
to decide.

## Decision

[`agent.py`](../../agent.py), linked as `stream-agent`, starts no agent. It
gives `git` and `gh` the app's sign-in, and you start your own agent in a shell
that has it.

## Consequences

- The setup works with any agent that runs on macOS or Linux.
- Starting an agent takes a longer command, which the
  [guide](../github-app.md#4-connect-your-agent) gives.
- The skills and `install.py` still target Claude Code.

## Rejected alternatives

- A script that starts Claude Code: it ties the setup to one harness.
