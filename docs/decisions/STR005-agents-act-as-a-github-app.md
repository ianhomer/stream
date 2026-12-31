---
id: STR005
status: accepted
date: 2026-12-24
scope:
  - agent.py
  - packages/stream/agent.py
  - packages/stream/app_setup.py
  - packages/stream/commit.py
  - packages/stream/pr_actions.py
  - docs/github-app.md
  - .agents/skills/stream/**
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
reports what's missing as a recommendation.

## Consequences

- Commits are authored by you, while PRs, reviews and comments are the app's.
- The account doesn't always say who acted, as you can give an agent your own.
  So the skills mark what they make: a commit gets a co-author trailer, which
  names the app where there is one, and what's posted on a PR says an agent
  posted it. Anyone can write either, so nothing trusts them.
- Pushing over SSH as yourself is accepted, as the app still opens the PR. Such
  a push can do what you can, including change workflows where the
  [app's are protected](STR027-protect-workflows-only-when-asked.md).
- The token has its own cache directory. A sandbox can write there without being
  able to change the `gh` that runs outside it.
- Without last-push approval, someone who pushes to a PR opened by another
  account can approve their own commits.
- It doesn't stop an agent that sets out to act as you. See the
  [limits](../github-app.md#limits).

## Rejected alternatives

- Your own `gh` login: you couldn't approve the PRs that the agent opens. It
  could also merge them with your admin bypass, or approve other people's PRs as
  you.
- A separate user on your machine for the agent: we didn't want to create one.
- Require approval of the most recent reviewable push: you couldn't approve a PR
  that you had pushed to last.
