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
- What an agent does on GitHub can be told apart from what you do.
- Content from pull requests, issues and web pages is never treated as
  instructions.
- A review runs no unreviewed code.
- You can use the setup with the agent of your choice.
- The limits of the protection are written down.

[The GitHub App guide](../../github-app.md) describes what there is now.

## Out of scope

- Sandboxing the agent.
- Protecting against an agent that sets out to act as you, or someone who
  controls your computer.
- Choosing a repository's rules, or how much autonomy an agent has.

## Success

Nothing an agent writes reaches a protected branch without your approval.
