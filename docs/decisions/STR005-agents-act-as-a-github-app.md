---
id: STR005
status: accepted
date: 2026-12-24
scope:
  - agent.py
  - packages/stream/agent.py
  - docs/github-app.md
  - .agents/skills/check/**
tags: [github, approval, credentials, security]
---

# Have a local agent act on GitHub as a GitHub App

## Context

A local agent must not merge a change without your approval. An agent that uses
your login can approve as you, and you can't approve a PR that your own account
opened.

## Decision

The agent's `gh` acts as a GitHub App, and the repository requires a code
owner's approval. The app opens the PRs, so you can approve them.
[The GitHub App guide](../github-app.md) has the setup, and `/check stream`
reports what is missing as a recommendation.

## Consequences

- Commits are attributed to you, while PRs, reviews and comments are the app's.
- Pushing over SSH as yourself is accepted, as the app still opens the PR. Such
  a push can do what you can, including change workflows.
- The token is cached in a directory of its own, so that a sandbox can write
  there without being able to change the `gh` that runs outside it.
- It doesn't stop an agent that sets out to act as you. See the
  [limits](../github-app.md#limits).

## Rejected alternatives

- Your own `gh` login: the agent could approve its own changes.
- A separate user on your machine for the agent: we didn't want to create one.
- Require approval of the most recent reviewable push: you couldn't approve a PR
  that you had pushed to last.
