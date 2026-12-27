---
id: STR024
status: accepted
date: 2026-12-27
scope:
  - .agents/skills/implement-change/**
  - .agents/skills/stream/**
  - .claude/agents/change-implementer.md
tags: [subagent, context, cost]
---

# Make changes in a subagent

## Context

Making a change ran in the session that asked for it, so each change added its
reading and output to that session's context, and was made with whatever else
the session had been doing.

## Decision

`implement-change` forks into an agent of its own, `change-implementer`, which
runs the session's model. As with
[`address-findings`](STR018-address-findings-in-a-subagent.md), it can't see the
conversation or ask the user, so it takes what was said as arguments and returns
its questions in its report.

## Consequences

- The session's context stays smaller, and each change starts clean.
- What the arguments leave out, the change doesn't know.
- A question takes another run to settle.
- `install.py` has to be run again to link the agent.
- A harness without forked skills runs it in the session, as before.

## Rejected alternatives

- Fork with the session's context: it costs as much as not forking.
