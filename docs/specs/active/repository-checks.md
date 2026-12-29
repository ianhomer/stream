---
id: repository-checks
status: active
date: 2026-12-25
scope:
  - .agents/skills/check/**
  - .agents/skills/common/**
  - .agents/skills/stream/**
  - packages/stream/branch_rules.py
  - packages/stream/installed.py
  - packages/stream/owners.py
  - packages/stream/pr_data.py
  - packages/stream/status.py
  - packages/stream/unfinished.py
tags: [check, guardrails, testing, voice, safety, security, github]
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
  the repository's GitHub settings included, so that you have only one to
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
- Guardrails and voice are judged by the repository's own guides. The check's
  standard judges testing and GitHub settings. A rule that a repository records
  in place of one in the standard applies to that repository alone.
- An exemption from any of these, a guardrail included, is made only where the
  user asks, apart from needing no check or approval to merge, below. An
  exemption isn't an end state: it says whether what it covers will be fixed
  later, or the rule will be changed.
- An exemption MUST be recorded: in the pull request if it's for that change
  alone. A long standing or wide ranging one from a guardrail goes under it in
  `GUARDRAILS.md`.
- Where a long standing or wide ranging exemption from another guide goes
  depends on whether the repository keeps decision records in it. The same goes
  for a rule that it records in place of one in the check's standard.
  - **Where it does:** in a decision record, unless its guidance says otherwise.
  - **Everywhere else:** in the guide that it's from. If a rule of the check's
    standard has no guide in the repository, it goes in `AGENTS.md`.
- If a repository starts keeping decision records later, those already in its
  guides or `AGENTS.md` still count. Only new ones go in decision records.
- Whoever writes such an exemption says which rule it's from, where it applies,
  who asked for it, why and how it will end. A rule recorded in place of one in
  the standard says which it replaces, what's done instead, who chose it and
  why.
- A review or check accepts either on the same conditions, wherever it's
  recorded. Later reviews and checks count it only from the default branch.
  - **An exemption:** it says how it will end, and covers only what it names. In
    a guide or `AGENTS.md`, it's marked as an exemption.
  - **A rule in place of one in the standard:** it says which rule it replaces
    and what's done instead.
- Nobody is told to start keeping decision records, even to record an exemption.
- A long standing or wide ranging exemption from a guardrail MUST be on the
  default branch before the change that needs it can pass review. That change
  links the pull request that records it.
- A pull request's approval, and then the explicit action to merge it, accept
  each exemption recorded in it. No comment or review does.
- An exemption recorded in a pull request is prominent in its description,
  marked ⚠️ **EXEMPTIONS**, so that the reviewer can't miss it.
- Where GitHub settings are checked, a default branch that needs no check or
  approval to merge always fails, whatever is recorded.
- Checking changes nothing. The one exception is that a check MAY cache the
  app's sign-in token.
- Checking runs no command from the repository it checks, such as its lint or
  tests.
- One aspect that can't be checked doesn't stop the others.
- A failure is told apart from a recommendation, and nothing unchecked is
  reported as passing.
- Each failure and recommendation says where the problem is and what to change.
- Each check lists its top five, or as many as you ask, or all. That includes
  work in flight, unfinished work and waiting decisions. Open pull requests and
  unfinished local work each have their own five.
- Each list says how many more there are, and how many of those are urgent. The
  limit never makes a failure look like a pass.
- Each point can be referred to by name.
- Each point that suggests a change has a priority by the size of its impact: P1
  large, P2 medium or P3 low.
- A point that's fixed isn't raised again. One with an exemption recorded for
  good is listed as an exemption, not a failure, until it's fixed or the rule is
  changed.
- An exemption never changes the rule itself. Needing no check or approval to
  merge stays a failure.

## Out of scope

- Changing GitHub settings, which are the user's to change.
- Reviewing a particular change.
- What's reported of the work in flight, unfinished work and decisions, which
  [change workflow](change-workflow.md) covers, apart from how many are listed.

## Success

After acting on the report, a repository has no failures left and fixed points
don't come back. Each exemption that's left says how it will end.
