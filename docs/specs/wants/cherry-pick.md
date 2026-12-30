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

# Make a repository that supports only the specs you want

## Need

A developer may want only some of what a repository with specs does. Its code
and instructions can serve several specs at once, so a copy of some can break.
Cutting them down by hand is slow, and the result falls behind.

## Requirements

### Choosing

- A `cherry-pick` skill works on any repository that has specs. It makes a new
  version of it that supports a subset of them.
- The skill doesn't assume the paths, commands or names of one repository.
- You can choose any subset of its specs, and of its guardrails and decisions
  where it has them. For example, all specs but one, or three specs without one
  guardrail.
- You can cherry-pick a part, with what it depends on.
- Where your choice doesn't hang together, it says what relies on what. That is,
  a chosen spec relies on a spec, guardrail or decision that you left out.
- You then choose for each: add it back, or drop the behaviour that relies on
  it.

### The new repository

- It's a new local Git repository, at a path you give.
- It has:
  - the chosen specs, guardrails and decisions
  - what the source repository has that they need, such as skills, agents,
    scripts and an installer
  - their tests and lint, where the source has them
  - a README
  - a record of the source and your choices, for later runs
- Code, skills and docs are rewritten, with what serves only the specs you
  didn't choose removed. So two runs with the same choices may differ a little.
- Nothing in it refers to what was left out.
- The tests and lint that come across pass.
- Where the source installs, it installs too.
- You can develop it as you do the source.

### Keeping it up to date

- Running `cherry-pick` again brings the new repository up to date.
- Changes made to it by hand are kept.
- Where it has a GitHub remote, the update is a pull request for you to review.
- Where an update conflicts with a change made by hand, it asks you.

## Out of scope

- Publishing each part as a package of its own.
- Creating the GitHub repository and pushing to it, which you do.

## Success

You cherry-pick a repository. Its tests and lint pass, nothing refers to what
you left out, and it installs. One change has run end to end from a
cherry-picked repository.

## Prerequisites

- What counts as a repository that has specs? For example, must they be in
  files, with a guide that says where, as this repository's are?
- Which spec formats and statuses can you choose from? Can you choose a spec
  that isn't met yet, such as a `want` here?
- How do you name the source: the repository you're in, a local path or a URL?
- May you cherry-pick from a repository you don't trust? Running its tests runs
  its code, with your access.
- What shows that the result works where the source has no tests or lint?
- Must success be shown on a source other than this repository too?
- [G1](../../../GUARDRAILS.md#g1-stay-within-the-intent) calls the skills parts
  to use or cherry-pick. Its list of what they help with doesn't include making
  a repository from another. Does it need changing first?
- [G8](../../../GUARDRAILS.md#g8-manual-mode-takes-one-operation-at-a-time)
  limits manual mode to four operations, and `install.py` links every skill but
  `stream` there. Is `cherry-pick` left out of manual mode, or does G8 change?
- A source may rule how it changes, and the new repository keeps that rule. For
  example, [`GUARDRAILS.md`](../../../GUARDRAILS.md#changes-and-exemptions) here
  changes in a pull request of its own. Does an update then open more than one?
- What does another run do where the new repository has no GitHub remote?
- Where you drop a guardrail, is the code that enforces it removed too? For
  example, `pr.py` here can't approve a pull request.
- Which files that no spec covers come across, such as a license or CI
  workflows?
- Cherry-picked from this repository, must it install and work beside this one?
  `install.py` never replaces what's there, and both would share skill names and
  `stream` folders.
- Is publishing each part as a package of its own really out of scope, now that
  you can make a repository of the parts you want?

## Work

- [ ] **W3 Choosing:** the `cherry-pick` skill takes a source repository and
      your choice from it, says what relies on what, and you settle it.

- [ ] **W4 Making the repository:** it writes the new repository from your
      choice, with a record of it. Its tests and lint pass, and it installs.

- [ ] **W5 Updating:** running it again updates the repository, keeps changes
      made by hand, and asks where they conflict.

- [ ] **W6 Trying it:** a change runs end to end from a cherry-picked
      repository, and what stops it is fixed. "You can cherry-pick a part, with
      what it depends on." is removed from
      [reusable skills](../active/reusable-skills.md), as this spec owns it.
