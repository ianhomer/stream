---
id: spec-driven
status: active
date: 2026-12-25
scope:
  - docs/specs/**
  - AGENTS.md
  - .agents/skills/check/**
  - .agents/skills/common/spec-first.md
  - .agents/skills/backfill-specs/**
  - .agents/skills/implement-change/**
  - .agents/skills/review-pr/**
  - .agents/skills/stream/**
tags: [specs, process, skills, check]
---

# Build what was agreed

## Need

A user working with agents explains what they want, and why, in a conversation.
The next session doesn't have it, so an agent can build something that wasn't
wanted, or that was ruled out.

What was built without a spec has the same problem. Nothing says that it's
wanted, so a change can break or remove it.

## Requirements

- A repository chooses whether a spec is agreed before a change is built. It can
  ask for one for all that's new, some areas, some kinds of change or none. Its
  `AGENTS.md`, or a guide that it points to, says so and how strictly, and the
  skills keep to it.
- Where that guidance doesn't ask for a spec first, the change is made without
  one, and nothing suggests a spec or asks about one. Saying where specs are
  doesn't ask for one.
- Where it does, asking for a change that needs one gets a pull request for the
  spec first. That's so with the `stream` skill, and in manual mode without it.
- Where it asks for a spec first but doesn't say which changes need one, some
  need none. Those are a fix, a refactor, docs, or work that fits within the
  specs there are. The agent judges the rest from the request:
  - **Probably not:** a few sentences bound it well, with a few quick questions
    at most.
  - **Probably:** it's bigger than that, or is likely to be delivered in steps.
  - **In doubt:** the agent asks the user.
- The user's word wins on whether there's a spec. They can ask for one whatever
  the size of the change, or go without one.
- A spec is agreed, and ready to start, once it has no outstanding prerequisites
  and the pull request that says so is approved and merged.
- Where the `stream` skill is installed, asking whether a spec is ready, or to
  get it ready, gets it reviewed for whether it's robust and complete for its
  need. In a want, each gap is settled in the spec, or is a prerequisite until
  it is. In a `wip` or `active` spec, the user is asked about each gap, and the
  spec stays as it is until they settle it. Only asking changes nothing.
- A change is made with the specs that cover it, and a review says where it goes
  against one that binds. That's a **RECOMMEND** finding, so it's open until one
  of these:
  - the change is fixed
  - the user declines the finding
  - the spec is changed, and that's merged
- [Review-trust](review-trust.md) says which branch's specs judge a change. A
  change to a spec is under review like any other.
- A repository's `AGENTS.md` says where its specs are, and the skills look
  there. A review reads that from the default branch.
- For any part of the repository, the user can find the specs that cover it.
- A spec's ID is a short title in kebab case that says what it covers, such as
  `spec-driven`.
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
  | `active`  | Met, apart from any gaps that it records     | Yes   |

- A spec that's replaced, or no longer wanted, is removed.
- A spec can become `active` once all its work is done and its requirements are
  met. An `active` spec no longer lists its work.
- Work that the user drops counts as done, and the change that makes the spec
  `active` says that the user dropped it. That change also removes or rewords
  any requirement that only the dropped work would have met, as the user
  chooses.
- An `active` spec can record its gaps: what was found, after it was thought
  met, that it needs and doesn't yet have. It lists them at its end, under
  "Gap".
- Each gap shows whether it's closed, and has an ID, `G1`, `G2` and so on. Once
  a gap is merged, its ID isn't changed, or reused in that spec.
- A gap is recorded only where the user asks for it or agrees to it.
- What a gap asks for is in the spec's requirements. They're added or changed
  with the gap, where need be.
- A spec with gaps is still `active`, and binds. A change isn't at fault for
  leaving a recorded gap unmet. The rest of the spec binds it as before.
- The user can ask to close all of a spec's gaps, or one that they name. Each
  gap is a change of its own. Where what they name could be more than one gap,
  they're asked which.
- The change that closes a gap marks it closed, and changes nothing else in the
  list. Once every gap is closed, the spec no longer lists them.
- A gap that the user drops counts as closed. The change that marks it says so,
  and removes or rewords the requirement as the user chooses.
- The user can see the gaps still open, among the work that's left.
- `/check alignment` shows which specs that bind are vague, out of date or in
  conflict, with a suggestion for putting each right. The user decides what to
  do.
- A spec is vague where two people could build different things from it, or
  couldn't agree on whether it's met.
- A repository without specs works as it does now.
- The user can have specs written for what a repository does that no spec
  covers, so that its specs can be made complete. That's everything it does for
  the people who use it, in code, skills and agents.
- For this, only a `wip` or `active` spec covers behaviour. What only a `want`
  spec describes is uncovered.
- A skill of its own, `backfill-specs`, does that. It's for occasional use: it
  runs only when the user asks for it, and is no part of day-to-day development.
- The skill only reads. Where a requirement says that it writes or extends a
  spec, it sets out a change that does so.
- The user can ask it to backfill one area of the repository. It then looks only
  there for what no spec covers, and writes or extends specs only for that.
  Without an area, it covers the whole repository.
- It's installed in manual mode too.
- It works on a repository with no specs, when the user asks for it there.
- In a repository with no specs, and no location for them in `AGENTS.md`, they
  go in `docs/specs`. A first pull request adds that location to `AGENTS.md`,
  before any pull request for a spec.
- Before it sets out any change, it shows the user the areas that no spec covers
  and the specs it proposes, and the user chooses. Where a `want` spec overlaps
  an area, it names that spec, so the user doesn't write it twice by accident.
- It asks the user about any behaviour that looks like a bug, and leaves that
  out of requirements until the user answers. If they say it's a bug, it stays
  out of the spec. It never fixes code.
- Where an existing spec's stated need already covers the gap, and only a
  handful of requirements are missing, it adds them to that spec. Otherwise it
  writes a new spec.
- It adds only to `wip` and `active` specs, never to `want` ones.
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
