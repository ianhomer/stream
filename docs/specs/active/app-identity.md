---
id: app-identity
status: active
date: 2026-12-30
scope:
  - agent.py
  - install.py
  - packages/stream/agent.py
  - packages/stream/app_setup.py
  - packages/stream/install.py
  - packages/stream/refused_push.py
  - .agents/skills/common/pushing.md
  - .agents/skills/common/refused-push.py
  - .agents/skills/common/workflow-protection.md
  - docs/github-app.md
tags: [github, app, credentials, sandbox, workflows, push, security]
---

# Let an agent act on GitHub as your app

## Need

A local agent that uses your GitHub login can do on GitHub whatever you can. You
want it to act as your own GitHub App instead, without falling back to your
login. You also want to know what happens when GitHub refuses its push.

## Requirements

### Acting as the app

- An agent's `gh` and `git` can act as your GitHub App. You can:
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

### Protecting CI workflows

- Protecting CI workflows from the agent is optional, and off by default.
- Once you choose it, it stays chosen until you turn it off.
- Settings that can't be understood are never taken to turn it off.

### Refused pushes

- When a push of a new change, or of fixes for review findings, is refused for
  lack of permission, the agent doesn't try another remote, login or token. It
  says why the push was refused.
- With protection on, when such a push is refused:
  - the agent doesn't suggest granting the app permission to change workflows
  - it hands the push to you
  - you can inspect what you're about to push without relying on the agent
  - the agent carries on once you've pushed

[The GitHub App guide](../../github-app.md) has the setup.
[STR005](../../decisions/STR005-agents-act-as-a-github-app.md) and
[STR027](../../decisions/STR027-protect-workflows-only-when-asked.md) say why it
works this way.

[Safe agents](safe-agents.md) covers what the app's identity may do and what
holds the agent back. [Repository checks](repository-checks.md) covers reporting
on the setup.

## Out of scope

- Registering the app, or changing its permissions, for you.
- Enforcing workflow protection, which GitHub does through the app's
  permissions.
- Stopping a push made as you, such as over SSH, from changing workflows.
- Sandboxing the agent.

## Success

In a session set up for it, what the agent does with `gh` on github.com is done
as your app, or fails. When GitHub refuses such a push, you know why, and the
agent hasn't found another way to make it.
