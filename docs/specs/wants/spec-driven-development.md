---
id: spec-driven-development
status: want
date: 2026-12-25
tags: [specs, process, skills, check]
---

# Build what was agreed in a spec

## Need

A developer working with agents explains what they want, and why, in a
conversation. The next session doesn't have it, so an agent can build something
that wasn't wanted, or that was ruled out.

## Requirements

- Something new has its spec agreed before it is built. A small change needs
  none.
- Only a person agrees a spec.
- A change is made with the specs that cover it, and a review says where it goes
  against one.
- For any part of the repository, you can find the specs that cover it.
- Each spec says enough to act on: what to aim for, and why.
- A spec's open questions are listed, so you can see what is left to agree.
- A spec that has been met can be told apart from one still being built.
- A replaced or retired spec is no longer followed, and is still there to read.
- You can see which specs are vague, out of date or in conflict, with a
  suggestion for putting each right. You decide what to do.
- A repository without specs works as it does now.

## Out of scope

- A tracker of tasks, priorities or dates.
- Requiring a repository to keep specs.
- Writing specs for what is already built.
- Rewriting specs unasked.
- Proving that the code meets a spec.

## Success

A new session builds what was agreed, without being told it again.

# TODOs

- What counts as new enough to need a spec?
- How does agreeing a spec first fit with
  [change workflow](../active/change-workflow.md), where asking for a change is
  enough to get a pull request?
- How does a skill find another repository's specs? Its `AGENTS.md` could say,
  as this one does.
- [G3](../../../GUARDRAILS.md#g3-stay-within-the-intent) doesn't mention specs.
  Does the intent need to widen before this is built?
- Reviews read the guides on `main`
  ([STR001](../../decisions/STR001-review-with-the-checks-on-main.md)). Should
  they read specs from there too?
- Which statuses does a spec need besides `want` and `active`, such as `met` or
  `retired`?
- Is finding out of date specs another aspect of `/check`, as in
  [repository checks](../active/repository-checks.md)?
