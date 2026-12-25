---
id: safe-agents
status: active
date: 2026-12-25
tags: [agents, approval, security, github]
---

# Keep control of what local agents change

## Need

A local agent runs with your access. You want its help without it merging a
change you haven't agreed to, or acting on instructions that aren't yours.

## Requirements

- A local agent can't merge without your approval, in a repository set up for
  that.
- The pull requests, reviews and comments of an agent can be told apart from
  yours.
- Content from pull requests, issues and web pages is never treated as
  instructions.
- A review runs no unreviewed code.
- You can use the setup with the agent of your choice.
- The limits of the protection are written down.

[The GitHub App guide](../../github-app.md) describes the approval setup there
is now. [REVIEW.md](../../../REVIEW.md) and the
[reviewer agent](../../../.claude/agents/pr-reviewer.md) cover untrusted content
and unreviewed code.

## Out of scope

- Sandboxing the agent.
- Protecting against an agent that sets out to act as you, or someone who
  controls your computer.
- Choosing a repository's rules, or how much autonomy an agent has.

## Success

In a repository set up for it, no change from an agent that isn't trying to act
as you merges without your approval.
