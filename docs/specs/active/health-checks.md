---
id: health-checks
status: active
date: 2026-12-25
scope:
  - .agents/skills/check/**
  - .agents/skills/common/**
  - .agents/skills/stream/**
  - packages/stream/branch_rules.py
  - packages/stream/fetch_default.py
  - packages/stream/installed.py
  - packages/stream/owners.py
  - packages/stream/pr_data.py
  - packages/stream/status.py
  - packages/stream/unfinished.py
tags: [check, guardrails, testing, voice, safety, security]
---

# Know whether a repository is set up well

## Need

A repository's owner who works with agents relies on it stating its limits,
being testable and being configured to hold back what isn't ready. It's hard to
tell by eye what's missing.

## Requirements

- One command reports on any repository. It reports only what's named. With
  nothing named, it reports everything these requirements ask of it, work in
  flight, unfinished work and waiting decisions included.
- The same command reports whether these skills are installed and configured,
  the repository's provider settings included, so that the user has only one to
  remember. It does so only where the `stream` skill is installed. Where it
  isn't, asking for that says it isn't available, and a check with nothing named
  leaves it out.
- It covers the guardrails, testing and voice.
- It reports whether the guardrails, specs, decisions and implementation agree,
  and whether each gap between them is explicit. It reports the most serious
  misalignments first.
- It reports the security vulnerabilities, security risks and unsafe practices
  in the repository, the most serious first. It never shows the value of a
  secret.
- When asked what to do next, it recommends the changes most worth making, and
  why.
- When asked for something mini, it lists small things to fix.
- When asked to optimise, it recommends ways to get the same result more
  efficiently. None changes what anything does or weakens a safeguard.
- Guardrails and voice are judged by the repository's own guides, as each rule
  reads with any exception beside it. The check's standard judges testing and
  provider settings. A rule that a repository records in place of one in the
  standard applies to that repository alone.
- Where provider settings are checked, a default branch that needs no check or
  approval to merge always fails, whatever is recorded.
- A check fetches the default branch before it starts, and judges the latest of
  it, not the user's checkout. Unfinished work, and how the machine is set up,
  are still read where they are. Where it can't fetch, it carries on and says
  that the report may be out of date.
- Checking changes none of the user's work. The only exceptions are that a check
  MAY cache the sign-in token of the agent's identity, and fetch from the
  repository's remote. A fetch updates only remote-tracking refs and adds the
  Git objects behind them.
- Checking runs no command from the repository it checks, such as its lint or
  tests.
- One aspect that can't be checked doesn't stop the others.
- A failure is told apart from a recommendation, and nothing unchecked is
  reported as passing.
- Each failure and recommendation says where the problem is and what to change.
- Each check lists its top five, or as many as the user asks, or all. That
  includes work in flight, unfinished work and waiting decisions. Open pull
  requests and unfinished local work each have their own five.
- Each list says how many more there are, and how many of those are urgent. The
  limit never makes a failure look like a pass.
- Each point can be referred to by name.
- Each point that suggests a change has a priority by the size of its impact: P1
  large, P2 medium or P3 low.
- A point that's fixed isn't raised again. One exempted in a pull request is
  raised until it's fixed or the rule is changed.
- A point that a [repository's own rule](guidelines.md#a-repositorys-own-rule)
  calls deliberate isn't raised again, as a failure or a recommendation.

## Out of scope

- Changing provider settings, which are the owner's to change.
- Making the changes it recommends.
- Reviewing a particular change.
- How an exemption, a change to a rule or a repository's own rule is made, which
  [guidelines](guidelines.md) covers.
- What's reported of the work in flight, unfinished work and decisions, which
  [track work](track-work.md) covers, apart from how many are listed.

## Success

After acting on the report, a repository has no failures left and fixed points
don't come back.
