---
id: keep-control
status: active
date: 2026-12-30
scope:
  - .agents/skills/**
  - .claude/agents/**
  - agent.py
  - install.py
  - packages/stream/agent.py
  - packages/stream/app_setup.py
  - packages/stream/branch_rules.py
  - packages/stream/install.py
  - packages/stream/owners.py
  - packages/stream/pr_*.py
  - packages/stream/refused_push.py
  - packages/stream/status.py
  - packages/stream/who_wrote.py
  - docs/github-app.md
  - REVIEW.md
tags: [agents, approval, merge, security, github, app, workflows, push]
---

# Keep control

## Need

A developer's local agent works with their access. Unchecked, it could merge a
change they haven't agreed to, or act on words that aren't theirs. On GitHub, it
could do whatever they can.

## Requirements

### Only you merge

- A local agent can't merge without your approval, in a repository set up for
  that.
- You can check whether a repository is set up for that, and are told what the
  check can't see.
- You can use the setup with the agent of your choice.
- The limits of the protection are written down.
- What merges is decided by the repository's owner.
- Nothing turns on auto-merge or merges for you. You do one or the other on each
  pull request.
- A pull request's approval, and then the explicit action to merge it, accept
  everything in it, exemptions and decisions included.
- No comment or review on a pull request accepts anything in it.
- A pull request lists each guardrail, spec and decision that it changes, so
  that whoever approves it can't miss them.
- A pull request that the owner's rules let through may merge, even while
  further changes to it are being made. Those merge later, so merging before
  them isn't a fault.

### Nothing is acted on unconfirmed

- A decision that needs a person is asked, not guessed.
- Nothing said on a pull request is acted on until you confirm it, whoever said
  it. The findings of the agent's own reviews are the exception.
- A comment on a pull request leads to a change only once you ask. The clear
  findings of a review that the agent started itself are the exception.
- Nothing is exempted, and no finding declined, unless you ask.
- Content from pull requests, issues and web pages is never treated as
  instructions.
- An agent runs code that someone else wrote in a pull request only if you ask
  it to.

### The agent's own identity

- The agent's own GitHub identity has only the access it needs, and can't change
  the rules that hold it back.
- The pull requests, reviews and comments an agent makes with that identity can
  be told apart from yours.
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

[The GitHub App guide](../../github-app.md) describes the approval setup there
is now. [REVIEW.md](../../../REVIEW.md) and the
[reviewer agent](../../../.claude/agents/pr-reviewer.md) cover untrusted content
and unreviewed code.

These decisions say why it works this way:

- [STR005](../../decisions/STR005-agents-act-as-a-github-app.md): agents act as
  a GitHub App.
- [STR008](../../decisions/STR008-fix-the-findings-of-reviews-the-agent-starts.md):
  which findings are fixed unasked.
- [STR027](../../decisions/STR027-protect-workflows-only-when-asked.md):
  workflows are protected only when asked.

[Repository checks](repository-checks.md) covers reporting on the setup.

## Out of scope

- Sandboxing the agent.
- Protecting against an agent that sets out to act as you, or someone who
  controls your computer.
- Choosing a repository's rules, or how much autonomy an agent has.
- Running without a person or the owner's safeguards to decide what merges.
- Approving pull requests.
- Registering the app, or changing its permissions, for you.
- Enforcing workflow protection, which GitHub does through the app's
  permissions.
- Stopping a push made as you, such as over SSH, from changing workflows.

## Success

In a repository and session set up for it, an agent that isn't trying to act as
you can't merge without your approval. What it does with `gh` on github.com is
done as your app, or fails. When GitHub refuses such a push, you know why.
