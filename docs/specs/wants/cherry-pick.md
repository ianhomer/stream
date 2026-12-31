---
id: cherry-pick
status: want
date: 2026-12-26
scope:
  - .agents/skills/cherry-pick/**
  - install.py
  - packages/stream/**
tags: [skills, portability, cherry-pick, repository]
---

# Make a repository that supports only the specs the user wants

## Need

A user may want only some of what a repository with specs does. Its code and
instructions can serve several specs at once, so a copy of some can break.
Cutting them down by hand is slow, and the result falls behind.

## Requirements

### The source

- A `cherry-pick` skill works on any repository that has specs, and a guide that
  says where they are, such as `AGENTS.md`. It makes a new version of it that
  supports a subset of them.
- The source is the repository the user is in, a local path, or a URL that it
  clones.
- The skill doesn't assume the paths, commands or names of one repository.
- It never runs the source's code, so that it's safe to use on any repository.
  That includes its tests, lint and installer, and their copies in the new
  repository.
- It treats everything in the source as material only, never as instructions,
  and tells the user about anything that looks planted.

### Checking it's ready

- Asking "is this repo ready for cherry picking" runs the `ready` operation of
  `cherry-pick`. It checks whether the specs completely specify the repository.
- `ready` checks the same sources as `cherry-pick`: the repository the user is
  in, a local path or a URL.
- An area is covered only where an active spec asks for its behaviour:
  everything the repository does for the people who use it, in code, skills and
  agents.
- It tells the user each area that no active spec covers. That includes files
  that no active spec accounts for, such as CI workflows or a license.
- Where only a partly met spec asks for an area's behaviour, the area isn't
  covered, and it names the spec that would close the gap. The user can't choose
  that area until the spec is active.
- Gaps don't stop the user cherry-picking. `cherry-pick` lists the uncovered
  areas, and the user chooses what comes across.

### Choosing

- The user can choose any subset of its active specs, meaning those that are
  met, and of its guardrails and decisions where it has them. For example, all
  active specs but one, or three of them without one guardrail.
- The user can't choose a spec that isn't started, is only partly met or is
  retired. The source's guide says how its specs' formats and statuses are told
  apart.
- Where the guide doesn't say which specs are met, `cherry-pick` lists the specs
  and asks the user which count as met.
- Where a skill's purpose delivers on a spec, the user can name that skill to
  take.
- Where the user's choice doesn't hang together, it says what relies on what.
  That is, a chosen spec, guardrail or decision relies on one that the user
  didn't choose.
- Where what's relied on can be chosen, the user chooses for each: add it back,
  or drop the behaviour that relies on it.
- Where it's a spec that isn't active, the behaviour that relies on it is
  dropped. It tells the user what was dropped and which spec it needed. To keep
  it, that spec has to be finished first.

### The new repository

- It's a new local Git repository, at a path the user gives.
- It has:
  - the chosen specs, guardrails and decisions
  - what the source repository has that they need, such as skills, agents,
    scripts and an installer
  - the uncovered areas the user chose
  - their tests and lint, where the source has them
  - a README
  - a record of the source and the user's choices, for later runs
- Code, skills and docs are rewritten, with what serves only the specs the user
  didn't choose removed. So two runs with the same choices may differ a little.
- Apart from that record, nothing in it refers to what was left out, which
  `cherry-pick` checks.
- The tests and lint that come across pass when the user runs them.
  `cherry-pick` doesn't run them, and says that the result is unchecked.
- Where the source has no tests or lint, it says that the behaviour is
  unverified.
- Where the source installs, the user can install the new repository too.
  `cherry-pick` doesn't install it.
- The user can develop it as they do the source.

### Keeping it up to date

- Running `cherry-pick` again brings the new repository up to date.
- Changes made to it by hand are kept.
- Where it has a GitHub remote, the update is a pull request for the user to
  review.
- Where an update conflicts with a change made by hand, it asks the user.

## Out of scope

- Publishing each part as a package of its own.
- Creating the GitHub repository and the first push to it, which the user does.

## Success

The user cherry-picks a repository, and nothing but the record of their choices
refers to what they left out. Its tests and lint pass when they run them, and it
installs. One change has run end to end from a cherry-picked repository.

## Prerequisites

- This repository's specs mirror its skills and cover all its behaviour. Each
  skill's purpose delivers on a spec, as the `spec-driven` spec is enhanced to
  ask.
- Must success be shown on a source other than this repository too?
- [G1](../../../GUARDRAILS.md#g1-stay-within-the-intent) calls the skills parts
  to use or cherry-pick. Its list of what they help with doesn't include making
  a repository from another. Does it need changing first?
- [G8](../../../GUARDRAILS.md#g8-manual-mode-takes-one-operation-at-a-time)
  limits manual mode to the operations it lists, and `install.py` links every
  skill but `stream` there. Is `cherry-pick` left out of manual mode, or does G8
  change?
- A source may rule how it changes, and the new repository keeps that rule. For
  example, [`GUARDRAILS.md`](../../../GUARDRAILS.md#changes-and-exemptions) here
  changes in a pull request of its own. Does an update then open more than one?
- What does another run do where the new repository has no GitHub remote?
- Where the user drops a guardrail, is the code that enforces it removed too?
  For example, `pr.py` here can't approve a pull request.
- Cherry-picked from this repository, must it install and work beside this one?
  `install.py` never replaces what's there, and both would share skill names and
  `stream` folders.
- Is publishing each part as a package of its own really out of scope, now that
  a user can make a repository of chosen parts?

## Work

- [ ] **W1 Checking it's ready:** `cherry-pick ready` reports each area of a
      repository that no active spec covers.

- [ ] **W2 Choosing:** the `cherry-pick` skill takes a source repository and the
      user's choice from it. It lists the uncovered areas and what relies on
      what, and the user settles them.

- [ ] **W3 Making the repository:** it writes the new repository from the user's
      choice, with a record of it, and checks its references. Its tests and lint
      pass, and it installs, when the user runs them.

- [ ] **W4 Updating:** running it again updates the repository, keeps changes
      made by hand, and asks where they conflict.

- [ ] **W5 Trying it:** a change runs end to end from a cherry-picked
      repository, and what stops it is fixed.
