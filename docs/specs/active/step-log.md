---
id: step-log
status: active
date: 2026-12-26
scope:
  - .agents/skills/**
  - packages/stream/pr_actions.py
  - packages/stream/pr_setup.py
  - packages/stream/step_log.py
  - packages/stream/who_wrote.py
tags: [agents, skills, logging, developer-experience]
---

# Follow the steps that the skills take

## Need

A developer with several agents at work can't see how far each has got, or
whether it took its steps.

## Requirements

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

While agents work, you can tell from one place what each last did.
