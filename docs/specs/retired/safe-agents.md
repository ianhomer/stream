---
id: safe-agents
status: retired
date: 2026-12-25
scope:
  - .agents/skills/**
  - .claude/agents/**
  - agent.py
  - packages/stream/agent.py
  - packages/stream/app_setup.py
  - packages/stream/branch_rules.py
  - packages/stream/owners.py
  - packages/stream/pr_*.py
  - packages/stream/refused_push.py
  - packages/stream/who_wrote.py
  - docs/github-app.md
  - REVIEW.md
tags: [agents, approval, security, github]
---

# Keep control of what local agents change

Replaced by [keep control](../active/keep-control.md), and for its review
requirements by [trust the review](../active/review-trust.md).

## Need

A local agent runs with your access. You want its help without it merging a
change you haven't agreed to, or acting on instructions that aren't yours.

## Success

In a repository set up for it, no change from an agent that isn't trying to act
as you merges without your approval. The agent's pull request stays blocked
until you approve it, and GitHub refuses the agent's own approval.
