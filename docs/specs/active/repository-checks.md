---
id: repository-checks
status: active
date: 2026-12-25
tags: [check, guardrails, testing, voice, safety, security, github]
---

# Know whether a repository is set up well

## Need

A repository's owner who works with agents relies on it stating its limits,
being testable and being configured to hold back what isn't ready. It is hard to
tell by eye what is missing.

## Requirements

- One command reports on any repository. It reports only what is named, or, when
  nothing is named, everything it can: all that these requirements ask of it,
  and the work in flight, unfinished work and decisions waiting on an owner.
- The same command reports whether these skills are installed and configured,
  such as the repository's GitHub settings, but only where the `stream` skill is
  installed. Where it isn't, asking for that says it isn't available, and a
  check with nothing named leaves it out.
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
- Guardrails and voice are judged by the repository's own guides. Testing and
  GitHub settings are judged by the standard that comes with the check, except
  where the repository records a rule of its own in place of one in the
  standard. That rule applies to that repository alone.
- Only an owner can make an exemption from any of these, a guardrail included,
  apart from needing no check or approval to merge, below. An exemption isn't an
  end state: it says whether what it covers will be fixed later, or the rule
  will be changed.
- An exemption MUST be recorded: in the pull request if it is for that change
  alone. If it is long standing or wide ranging, one from a guardrail is in
  `GUARDRAILS.md`, under that guardrail, and one from another guide in a
  decision record.
- A long standing or wide ranging exemption from a guardrail MUST be on the
  default branch before the change that needs it can pass review. That change
  links the pull request that records it.
- An owner's approval of a pull request approves each exemption recorded in it
  at the time. One added or changed later needs a new approval, or an owner's
  comment or review. Installed with comment-for-accept, an owner also has to
  confirm each with a comment or review. One recorded for good on the default
  branch counts as it stands.
- Opening a pull request, or an agent's note, never makes or approves an
  exemption.
- An exemption recorded in a pull request is prominent in its description,
  marked ⚠️ **EXEMPTIONS**, so that the reviewer can't miss it.
- Where GitHub settings are checked, a default branch that needs no check or
  approval to merge is always reported as a failure, whatever the repository
  records.
- Checking changes nothing.
- Checking runs no command from the repository it checks, such as its lint or
  tests.
- One aspect that can't be checked doesn't stop the others.
- A failure is told apart from a recommendation, and nothing unchecked is
  reported as passing.
- Each failure and recommendation says where the problem is and what to change.
- Each check, those of the work in flight, unfinished work and waiting decisions
  included, lists its top five unless asked for another number or for all. Open
  pull requests and unfinished local work each have their own five. It says how
  many more there are, and how many of those are urgent. The limit never makes a
  failure look like a pass.
- Each point can be referred to by name.
- Each point that suggests a change has a priority by the size of its impact: P1
  large, P2 medium or P3 low.
- A point that is fixed is not raised again. One with an exemption recorded for
  good is listed as an exemption, not a failure, until it is fixed or the rule
  is changed. An exemption never changes the rule itself. Needing no check or
  approval to merge stays a failure.

## Out of scope

- Changing GitHub settings, which are the user's to change.
- Reviewing a particular change.
- What is reported of the work in flight, unfinished work and decisions, which
  [change workflow](change-workflow.md) covers, apart from how many are listed.

## Success

After acting on the report, a repository has no failures left, fixed points
don't come back, and each exemption that is left says how it will end.
