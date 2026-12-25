---
id: intent-led-changes
status: want
date: 2026-12-25
tags: [specs, decisions, skills, developer-experience]
---

# Make changes that follow what was agreed

## Need

A developer working with agents explains what they want, and why, in a
conversation. The next session doesn't have it, so an agent can undo a decision
or build something that was ruled out.

## Requirements

- A change is made with the specs and decisions that cover it, in any
  repository that keeps them.
- Something new has its spec agreed before it is built. A small change needs
  none.
- A choice made during a change, which later changes need to know about, is
  recorded in the same pull request.
- A review says where a change goes against a spec or decision.
- Only a person agrees a spec or accepts a decision.
- A repository without specs or decisions works as it does now.

## Out of scope

- A tracker of tasks, priorities or dates.
- Requiring a repository to keep specs or decisions.
- Writing specs for what is already built.

## Success

A new session makes a change that fits what was agreed, without being told it
again.

**TODO:** what counts as new enough to need a spec?

**TODO:** how does a skill find another repository's specs and decisions? Its
`AGENTS.md` could say, as this one does.

**TODO:**
[G3](../../../GUARDRAILS.md#g3-stay-within-the-intent) doesn't mention specs or
decisions. Does the intent need to widen before this is built?

**TODO:** reviews read the guides on `main`
([STR001](../../decisions/STR001-review-with-the-checks-on-main.md)). Should
they read specs and decisions from there too?

**TODO:** how does agreeing a spec first fit with
[change workflow](../active/change-workflow.md), where asking for a change is
enough to get a pull request?
