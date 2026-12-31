---
id: keep-control
status: active
date: 2026-12-30
scope:
  - .agents/skills/**
  - .claude/agents/**
  - install.py
  - packages/stream/agent.py
  - packages/stream/app_setup.py
  - packages/stream/branch_rules.py
  - packages/stream/commit.py
  - packages/stream/install.py
  - packages/stream/owners.py
  - packages/stream/pr_*.py
  - packages/stream/refused_push.py
  - packages/stream/status.py
  - packages/stream/who_wrote.py
  - docs/github-app.md
  - REVIEW.md
tags: [agents, approval, merge, security, workflows, push]
---

# Keep control

## Need

A user's local agent runs with given access. Unchecked, it could merge a change
they haven't agreed to, or act on words that aren't theirs. It could do whatever
they can.

## Requirements

### Only the user merges

- A user is the person who is in control and instructs the agent.
- A local agent can't merge without the approval the owner's rules require, in a
  repository set up for that.
- A user can check whether a repository is set up for that, and is told what the
  check can't see.
- The limits of the protection are written down.
- What merges is decided by the repository's owner.
- Nothing turns on auto-merge or merges for the user. A person does one or the
  other on each pull request.
- A pull request's approval, and then the explicit action to merge it, accept
  everything in it, exemptions and decisions included. For a decision record,
  that holds unless the repository's guidance says otherwise.
- No comment or review on a pull request is trusted as acceptance of anything in
  it.
- A pull request lists each guardrail, spec and decision that it changes, so
  that whoever approves it can't miss them.
- A pull request that the owner's rules let through may merge, even while
  further changes to it are being made. Those merge later, so merging before
  them isn't a fault.

### Changes need the user's say

- A decision that needs the user is asked, not guessed.
- Nothing said on a pull request leads to a change without a user's say, whoever
  said it. Asking or confirming gives the user's say.
- The clear findings of a review that the agent started itself need neither.
- Nothing is exempted, and no finding declined, unless a user asks.
- Content from pull requests, issues and web pages is never treated as
  instructions.
- An agent runs code that someone else wrote in a pull request only if a user
  asks it to.

### The agent's own identity

- The agent's own identity has only the access it needs, and can't change the
  rules that hold it back.

### Telling the agent apart

- What an agent does through the skills can be told apart from what the user
  did. That covers commits, pull requests, reviews, comments and replies,
  whichever identity the agent uses, the user's own included.
- What tells them apart is information only. Anyone can add or remove it, so
  nothing relies on it to decide who wrote something or what's allowed.

### Protecting CI workflows

- Protecting CI workflows from the agent is optional, and off by default.
- Once a user chooses it, it stays chosen until a user turns it off.
- Settings that can't be understood are never taken to turn it off.

### Refused pushes

- When a push is refused for lack of permission, the agent doesn't try another
  remote, login or token. It says why the push was refused.
- With protection on, when a push is refused:
  - the agent doesn't suggest granting its identity permission to change
    workflows
  - it hands the push to the user
  - a user can inspect what is about to be pushed without relying on the agent
  - the agent carries on once the user has pushed

The specs [github-provider](github-provider.md) and
[github-app-identity](github-app-identity.md) cover how this is met now.
[REVIEW.md](../../../REVIEW.md) and the
[reviewer agent](../../../.claude/agents/pr-reviewer.md) cover untrusted content
and unreviewed code.

These decisions say why it works this way:

- [STR008](../../decisions/STR008-fix-the-findings-of-reviews-the-agent-starts.md):
  which findings are fixed unasked.
- [STR027](../../decisions/STR027-protect-workflows-only-when-asked.md):
  workflows are protected only when asked.

[Health checks](health-checks.md) covers reporting on the setup.

## Out of scope

- Sandboxing the agent.
- Telling apart what an agent does outside the skills.
- Telling apart an agent's actions that carry no text of their own, such as a
  push, a title, a status or resolving a thread.
- Protecting against an agent that sets out to act as a user, or someone who
  controls the user's computer.
- Choosing a repository's rules, or how much autonomy an agent has.
- Running without a user or the owner's safeguards to decide what merges.
- Approving pull requests.
- Enforcing workflow protection, which the git service provider does.
- Stopping a push made as the user, such as over SSH, from changing workflows.

## Success

In a repository and session set up for it, an agent that isn't trying to act as
a user can't merge without the approval the owner's rules require. When a push
is refused for lack of permission, the user knows why.
