---
id: spec-driven-development
status: wip
date: 2026-12-25
scope:
  - docs/specs/**
  - AGENTS.md
  - .agents/skills/check/**
  - .agents/skills/backfill-specs/**
  - .agents/skills/implement-change/**
  - .agents/skills/review-pr/**
  - .agents/skills/stream/**
tags: [specs, process, skills, check]
---

# Build what was agreed in a spec

## Need

A developer working with agents explains what they want, and why, in a
conversation. The next session doesn't have it, so an agent can build something
that wasn't wanted, or that was ruled out.

What was built without a spec has the same problem. Nothing says that it's
wanted, so a change can break or remove it.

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
- Where the `stream` skill is installed, asking whether a spec is ready, or to
  get it ready, gets it reviewed for whether it's robust and complete for its
  need. In a want, each gap is settled in the spec, or is a prerequisite until
  it is. In a `wip` or `active` spec, you're asked about each gap, and the spec
  stays as it is until you settle it. Only asking changes nothing.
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
- Requirements have no IDs. A review names the spec, and quotes the requirement
  that a change goes against.
- A spec's ID is best left as it is, but can change where there's a need. The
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

- A spec can become `active` once all its work is done and its requirements are
  met. An `active` spec no longer lists its work.
- Work that you drop counts as done, and the change that makes the spec `active`
  says that you dropped it. That change also removes or rewords any requirement
  that only the dropped work would have met, as you choose.
- A retired spec is kept to read, and says what replaced it or why it was
  dropped.
- `/check alignment` shows which specs that bind are vague, out of date or in
  conflict, with a suggestion for putting each right. You decide what to do.
- A spec is vague where two people could build different things from it, or
  couldn't agree on whether it's met.
- A repository without specs works as it does now.
- You can have specs written for what a repository does that no spec covers, so
  that its specs can be made complete. That's everything it does for its user,
  in code, skills and agents.
- For this, only a `wip` or `active` spec covers behaviour. What only a `want`
  or `retired` spec describes is uncovered.
- A skill of its own, `backfill-specs`, does that. It's for occasional use: it
  runs only when you ask for it, and is no part of day-to-day development.
- You can ask it to backfill one area of the repository. It then looks only
  there for what no spec covers, and writes or extends specs only for that.
  Without an area, it covers the whole repository.
- It's installed in manual mode too.
- It works on a repository with no specs, when you ask for it there.
- In a repository with no specs, and no location for them in `AGENTS.md`, they
  go in `docs/specs`. A first pull request adds that location to `AGENTS.md`,
  before any pull request for a spec.
- Before it writes anything, it shows you the areas that no spec covers and the
  specs it proposes, and you choose. Where a `want` or `retired` spec overlaps
  an area, it names that spec, so you don't bring back something retired by
  accident.
- It asks you about any behaviour that looks like a bug, and leaves that out of
  requirements until you answer. If you say it's a bug, it stays out of the
  spec. It never fixes code.
- Where an existing spec's stated need already covers the gap, and only a
  handful of requirements are missing, it adds them to that spec. Otherwise it
  writes a new spec.
- It adds only to `wip` and `active` specs, never to `want` or `retired` ones.
- A new spec that it writes for what's already built is `active`, and is agreed
  by approving its pull request.
- Each spec that it writes or extends has its own pull request.

## Out of scope

- Tracking tasks, priorities or dates, beyond the sequence of a spec's work.
- Requiring a repository to keep specs.
- Rewriting specs unasked.
- Proving that the code meets a spec.

## Success

A new session builds what was agreed, without being told it again.

What a repository does can be covered by specs, all at once or an area at a
time, so a review can say when a change goes against it.

## Work

- [ ] **W1 Backfill specs:** add the `backfill-specs` skill, which finds what a
      repository, or one area of it, does that no spec covers, and writes or
      extends specs for it. Update the [specs guide](../README.md), which says a
      new spec starts as a want, to allow an `active` one for what's already
      built.
