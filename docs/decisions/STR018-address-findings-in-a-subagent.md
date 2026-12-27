---
id: STR018
status: accepted
date: 2026-12-27
scope:
  - .agents/skills/address-findings/**
  - .agents/skills/stream/**
  - .claude/agents/findings-fixer.md
tags: [review, subagent, model, cost]
---

# Address findings in a subagent that runs Sonnet

## Context

Addressing findings ran in the session that asked for it, so it carried that
session's whole context and used its model.

## Decision

`address-findings` forks into an agent of its own, `findings-fixer`, which runs
Sonnet. It can't see the conversation or ask the user, so it takes what was said
as arguments and returns its questions in its report.

## Consequences

- The session's context stays smaller, and each run costs less.
- A question takes another run to settle.
- What the fixer knows of the change is what the PR says.
- A harness without forked skills runs it in the session, as before.

## Rejected alternatives

- Fork with the session's context: it costs as much as not forking.
