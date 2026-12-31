---
id: track-work
status: active
date: 2026-12-30
scope:
  - .agents/skills/**
  - packages/stream/pr_actions.py
  - packages/stream/pr_data.py
  - packages/stream/pr_setup.py
  - packages/stream/status.py
  - packages/stream/step_log.py
  - packages/stream/unfinished.py
  - packages/stream/who_wrote.py
tags: [agents, pull-request, status, unfinished, decisions, logging, skills]
---

# Track work

## Need

A developer with several agents at work loses sight of it. They can't tell
what's under way, what needs them, what was left unfinished or which steps each
agent took.

## Requirements

- You can see the work in flight, and what needs you.
- You can ask where a pull request is up to and have it carried on. An example
  is after you decline a finding or ask for an exemption.
- You can see every decision that's waiting to be made or accepted.
  [Health checks](health-checks.md) says how many are listed.
- You can see what was started and not finished, in your checkout as well as on
  the git service provider.
- You can see the steps taken, on which repository and pull request, and whether
  each worked, while the work goes on.
- Steps are logged unless you turn that down.
- You can choose the lowest level that's logged, and each line says its level.
- Work from any agent harness is logged in one place.
- Several agents and scripts can log at once without losing or mixing lines.
- Failing to log never fails a step.
- You can choose where the log goes, so that a sandbox can write to it.
- Showing the log is safe, whatever an agent has written to it.

## Out of scope

- Checking that steps were taken in the right order. We want this later.
- Proof of what was done: an agent can leave out a line or write a false one.
- Clearing or rotating the log.

## Success

You can tell what's in flight, what needs you and what was left unfinished, and
carry it on. While agents work, you can tell from one place what each last did.
