---
id: optional-exemptions
status: want
date: 2026-12-27
tags: [exemptions, owner, install, feature-flag, skills, review]
---

# Make exemptions something you can turn off

## Need

The exemption process is opinionated: who can make an exemption, how it is
confirmed, how it ends and where it is recorded. A developer who wants the rest
of these skills can't leave it out, and someone who wants to change it has to
find it across several skills.

## Requirements

- How an exemption is made, confirmed, recorded and judged is kept in one place
  of its own, not spread across the skills.
- You choose at install whether exemptions are allowed, with a feature flag.
- They are allowed by default, including in the default `stream` mode, and then
  work as they do now.
- With them turned off, a change that breaks one of the repository's guides is
  fixed, or the guide is changed. No one can exempt it, an owner included.
- With them turned off, no skill offers, asks for, records or accepts an
  exemption.
- With them turned off, owners still accept decisions and decline findings that
  are not breaches of a guide.
- A rule of the repository's own that replaces one in the testing or healthcheck
  standard isn't an exemption, and works either way.
- It is clear whether exemptions are allowed, such as in what a review or check
  reports.
- A change can't turn them on for its own review.
- The review and findings skills still each work on their own, as
  [G7](../../../GUARDRAILS.md#g7-the-change-review-and-findings-skills-stand-alone)
  requires.

## Out of scope

- Changing who counts as an owner, or how an exemption works when allowed.
- Other ways of making exemptions than the one there is now.
- Removing exemptions that a repository has already recorded.

## Success

Installed as usual, nothing changes. Installed with exemptions turned off, a
breach of a guide stays open until it is fixed or the guide is changed, and you
are never asked to exempt it. A change to the exemption process is made in one
place.

# TODOs

- With exemptions off, does one already recorded on the default branch, in
  `GUARDRAILS.md` or a decision record, still excuse its point? Recommended: no,
  and it is reported as a failure that names the record, so that off means off.
  The exclusions a guardrail lists are part of the rule, and stay.
- Is the choice remembered? The install mode isn't
  ([STR019](../../decisions/STR019-install-in-stream-or-standalone-mode.md)), so
  a later install without the flag would allow exemptions again.
- Is the choice separate from the mode, so that `standalone` can have them on or
  off too? Recommended: yes, on by default in both.
- Is a choice per install enough? The rules belong to a repository, so two
  people could get different verdicts on the same pull request. Should a
  repository be able to say for itself?
- [Repository checks](../active/repository-checks.md) and
  [change workflow](../active/change-workflow.md) say that an owner can make an
  exemption. They need to say "where exemptions are allowed" once this is built.
- [Local review](local-review.md) allows no exemptions in local mode. Should it
  use this setting's behaviour, whatever was chosen at install?
