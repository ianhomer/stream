---
id: optional-exemptions
status: want
date: 2026-12-27
scope:
  - .agents/skills/**
  - .claude/agents/**
  - install.py
  - packages/stream/install.py
tags: [exemptions, install, feature-flag, skills, review]
---

# Make exemptions something a user can turn off

## Need

The exemption process is opinionated: who can make an exemption, how it's
accepted, how it ends and where it's recorded. A user who wants the rest of
these skills can't leave the process out. Changing it means finding it in
several skills.

## Requirements

- How an exemption is made, accepted, recorded and judged is kept in one place
  of its own, not spread across the skills.
- The user chooses at install whether exemptions are allowed, with a feature
  flag.
- They're allowed by default, including in the default `stream` mode, and then
  work as they do now.
- With them turned off, a change that breaks one of the repository's guides is
  fixed, or the guide is changed. No one can exempt it.
- With them turned off, no skill offers, asks for, records or accepts an
  exemption.
- With them turned off, decisions are still accepted, and the user can still
  decline findings that aren't breaches of a guide.
- A rule of the repository's own that replaces one in the testing or healthcheck
  standard isn't an exemption, and works either way.
- It's clear whether exemptions are allowed, such as in what a review or check
  reports.
- A change can't turn them on for its own review.
- The review and findings skills still each work on their own, as
  [G7](../../../GUARDRAILS.md#g7-the-change-review-and-findings-skills-stand-alone)
  requires.

## Out of scope

- Changing how an exemption works when allowed.
- Other ways of making exemptions than the one there is now.
- Removing exemptions that a repository has already recorded.

## Success

Installed as usual, nothing changes. With exemptions off, a breach stays open
until it's fixed or the guide is changed. The user is never asked to exempt it.

A change to the exemption process is made in one place.

## Prerequisites

- With exemptions off, does one already recorded on the default branch, in
  `GUARDRAILS.md` or a decision record, still excuse its point? Recommended: no,
  and it's reported as a failure that names the record, so that off means off.
  The exclusions a guardrail lists are part of the rule, and stay.
- Is the choice remembered? The install mode isn't
  ([`install.py`](../../../packages/stream/install.py) says why), so a later
  install without the flag would allow exemptions again.
- Is the choice separate from the mode, so that `manual` can have them on or off
  too? Recommended: yes, on by default in both.
- Is a choice per install enough? The rules belong to a repository, so two
  people could get different verdicts on the same pull request. Should a
  repository be able to say for itself?
- [Guidelines](../active/guidelines.md),
  [track work](../active/track-work.md) and
  [keep control](../active/keep-control.md) say that the user can ask for an
  exemption. Agree that they'll say "where exemptions are allowed" once this is
  built.
- [Trust the review](../active/review-trust.md) says a review judges a change by
  the recorded exemptions on the default branch. Agree that it'll say "where
  exemptions are allowed" once this is built.
- [Local mode](local-mode.md) allows no exemptions. Should it use this setting's
  behaviour, whatever was chosen at install?

## Work

- [ ] **W1 One place:** how an exemption is made, accepted, recorded and judged
      moves to one place of its own, and works as it does now.

- [ ] **W2 The choice:** the user chooses at install whether exemptions are
      allowed, which is the default. Reviews and checks say which it is.

- [ ] **W3 Turned off:** no skill offers, asks for, records or accepts an
      exemption, and a breach is fixed or the guide is changed. The active specs
      that mention exemptions allow for that.
