---
id: github-app-identity
status: active
date: 2026-12-31
scope:
  - .agents/skills/common/workflow-protection.md
  - agent.py
  - docs/github-app.md
  - packages/stream/agent.py
  - packages/stream/app_setup.py
tags: [github, app, identity, credentials, token, sandbox, security, workflows]
---

# Give the agent its own identity on GitHub

## Need

A user's local agent that uses their login can do whatever they can, approving
as them included. They also can't approve a pull request that their own account
opened.

A GitHub App can give the agent
[an identity of its own](keep-control.md#the-agents-own-identity).

## Requirements

- An agent's `gh` and `git` can act as the user's GitHub App. The user can:
  - start the agent with a `gh` that acts as the app
  - run a single `gh` command as the app
  - have `git` sign in as the app
  - get a token for other tools
- The app's token is given to `git` only for `https://github.com`.
- Where the app isn't set up, or no token can be had, the app's `gh` fails. It
  never uses another login.
- The app's `gh` and `git` work in a sandbox where the token's cache is the only
  one of the app's files it can write.
- What such a sandbox needs can be made before it starts.
- A failure says what's wrong.

[The GitHub App guide](../../github-app.md) says how to set the app up, and its
limits.

These decisions say why it works this way:

- [STR005](../../decisions/STR005-agents-act-as-a-github-app.md): agents act as
  a GitHub App.
- [STR027](../../decisions/STR027-protect-workflows-only-when-asked.md):
  workflows are protected only when asked.

## Out of scope

- Registering the app, or changing its permissions, for the user.
- Enforcing [workflow protection](keep-control.md#protecting-ci-workflows),
  which GitHub does through the app's permissions.

## Success

In a session set up for it, what an agent does with `gh` on github.com is done
as the user's app, or fails. That holds for an agent that isn't trying to act as
the user.
