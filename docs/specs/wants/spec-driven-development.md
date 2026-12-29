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

- Something new has its spec agreed before it's built. That's a substantial
  addition or change to what a user can rely on.
- These need no spec of their own: a fix, a refactor, docs, or work that fits
  within the specs there are.
- The agent judges from the request whether it needs a spec:
  - **Probably not:** a few sentences bound it well, with a few quick questions
    at most. Asking for it gets a pull request for the change, as now.
  - **Probably:** it's bigger than that, or is likely to be delivered in steps.
    Asking for it gets a pull request for the spec first.
  - **In doubt:** the agent asks you.
- Your word wins on whether there's a spec. You can ask for one whatever the
  size of the change, or go without one.
- A spec is agreed, and ready to start, once it has no outstanding prerequisites
  and the pull request that says so is approved and merged.
- A change is made with the specs that cover it, and a review says where it goes
  against one that binds. That's a **RECOMMEND** finding, so it's open until one
  of these:
  - the change is fixed
  - you decline the finding
  - the spec is changed, and that's merged
- A change is judged by the specs on the default branch, so that it can't loosen
  the spec it's judged by. A change to a spec is under review like any other.
- A repository's `AGENTS.md` says where its specs are, and the skills look
  there. A review reads that from the default branch too.
- For any part of the repository, you can find the specs that cover it.
- A spec's ID is a short title in kebab case that says what it covers, such as
  `spec-driven-development`.
- Each requirement has an ID of the same kind, such as `user-decides-if-spec`,
  so that a review can say which one a change goes against. It's never a bare
  number or code, such as `R3`.
- An ID is best left as it is, but can change where there's a need. The
  repository is the source of truth, as it stands at the time. So anything
  outside it that names an ID may go out of date.
- Each spec says enough to act on: what to aim for, and why.
- A spec lists its prerequisites: all that has to be done before work on it
  starts, such as a question to settle or a change to make elsewhere. Each is
  removed once it's done.
- A spec lists its work: the changes that build it, in sequence. Each is likely
  to be one task, and one change to the repository.
- A spec's status says where it's up to, and whether it binds a change:

  | Status    | Meaning                                      | Binds |
  | --------- | -------------------------------------------- | ----- |
  | `want`    | Not started, whether or not it's ready to be | No    |
  | `wip`     | Started, and only partly met                 | Yes   |
  | `active`  | Met                                          | Yes   |
  | `retired` | Replaced, or no longer wanted                | No    |

- A retired spec is kept to read, and says what replaced it or why it was
  dropped.
- `/check alignment` shows which specs that bind are vague, out of date or in
  conflict, with a suggestion for putting each right. You decide what to do.
- A spec is vague where two people could build different things from it, or
  couldn't agree on whether it's met.
- A repository without specs works as it does now.

## Out of scope

- Tracking tasks, priorities or dates, beyond the sequence of a spec's work.
- Requiring a repository to keep specs.
- Writing specs for what's already built.
- Rewriting specs unasked.
- Proving that the code meets a spec.

## Success

A new session builds what was agreed, without being told it again.

## Prerequisites

- [G1](../../../GUARDRAILS.md#g1-stay-within-the-intent) has "agree what to
  build, and build to it" added to what the skills help with, in a guardrails
  pull request.

## Work

1. **Spec format:** the [specs guide](../README.md) covers requirement IDs, the
   statuses and how to find the specs for a part of the repository. The other
   wants list their prerequisites and work, in place of TODOs.
2. **Requirement IDs:** every existing spec has an ID for each of its
   requirements, all in one change.
3. **Making a change:** `implement-change` finds the specs that bind and cover
   the change, where `AGENTS.md` says they are, and keeps to them.
4. **Reviewing a change:** `review-pr` checks it against those specs on the
   default branch, and names the requirement that it goes against.
5. **Starting from a request:** `stream` judges whether a request needs a spec,
   and opens a pull request for the spec first where it does.
   [Change workflow](../active/change-workflow.md) is updated to allow for that.
6. **Checking specs:** `/check alignment` goes by which specs bind, not which
   are agreed, and flags vague ones. `/check next` offers the wants that are
   ready to start.
