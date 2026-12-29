---
id: STR018
status: accepted
date: 2026-12-27
scope:
  - .agents/skills/address-findings/**
  - .agents/skills/implement-change/**
  - .agents/skills/stream/**
  - .claude/agents/change-implementer.md
  - .claude/agents/findings-fixer.md
supersedes: STR024
tags: [review, subagent, model, context, cost]
---

# Make changes and address findings in subagents, with findings on Sonnet

## Context

Making changes and addressing findings ran in the session that asked for them.
Each carried that session's whole context, used its model, and added its own
reading and output to the session.

## Decision

These skills each fork into an agent of their own:

| Skill              | Agent                | Model         |
| ------------------ | -------------------- | ------------- |
| `address-findings` | `findings-fixer`     | Sonnet        |
| `implement-change` | `change-implementer` | The session's |

Neither can see the conversation or ask the user. Each takes what was said as
arguments, and returns its questions in its report.

## Consequences

- The session's context stays smaller, and each run starts clean.
- Each run of `address-findings` costs less.
- A question takes another run to settle.
- What the arguments leave out, a change doesn't know. What the fixer knows of
  the change is what the PR says.
- `install.py` has to be run again to link a new agent.
- A harness without forked skills runs them in the session, as before.

## Rejected alternatives

- Fork with the session's context: it costs as much as not forking.
