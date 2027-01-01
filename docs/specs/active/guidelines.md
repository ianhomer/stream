---
id: guidelines
status: active
date: 2026-12-30
scope:
  - docs/decisions/**
  - docs/specs/active/health-checks.md
  - docs/specs/active/review-trust.md
  - AGENTS.md
  - GUARDRAILS.md
  - REVIEW.md
  - TESTING.md
  - VOICE.md
  - .agents/skills/**
  - .github/pull_request_template.md
  - packages/stream/decisions.py
  - packages/stream/lint.py
tags: [guidelines, guardrails, decisions, exemptions, skills, check]
---

# Keep to guidelines

## Need

A repository's guardrails, guides and decisions say how to work in it. An agent
can lose sight of them, or set one aside to get a change through. When a change
would alter or go against them, the user weighs in.

Repositories differ in what they keep, so the skills have to fit each one.

## Requirements

### No records, no change

A repository keeps decision records only where `AGENTS.md` on its default
branch, or a guide it points to, says it keeps them in the repository.
Everywhere else, records change nothing in how the skills work, apart from where
[a repository's own rule](#a-repositorys-own-rule) goes:

- No record is drafted unasked, and no choice is named as needing one.
- No review finding or check point is about a missing record.
- Nobody is told to start keeping them, even to record such a rule.

### The repository's way wins

Where a repository keeps records, its own guidance decides:

- where and how they're kept, such as one file for them all, or its own format,
  numbering or status names
- which choices need one, and who writes it
- how one is accepted, corrected, replaced or dropped
- how they guide a change or a review

The [defaults](#defaults) fill only what the guidance leaves unsaid, one point
at a time. The records already there set the form too, such as their layout and
status names. Nobody moves or re-marks them to fit our defaults.

For example, a guide may say that an accepted record is never edited. An agent
then does what the guide says instead. If it says no more than that, the pull
request's description says what's out of date.

### Safeguards that always hold

These come from our [guardrails](../../../GUARDRAILS.md) and
[review-trust](review-trust.md). A repository's guidance can add to them, but
not loosen them, or any other limit the skills have, such as a review running no
command:

- [Review-trust](review-trust.md)'s default-branch rule holds for decisions and
  the guidance about them. The one exception is
  [a reversal that the user asked for](#reversals).
- What a pull request proposes doesn't count until it's merged.
- An agent ends a decision only where the user asks, whether by replacing it,
  dropping it or marking it `not-needed`.
- Where a decision disagrees with a guardrail, the guardrail wins.

### Reversals

[Review-trust](review-trust.md) says when a review passes a change that goes
against a decision or ends it, and where it lists each reversal.

### Exemptions

A guide here means the guardrails, the voice, `TESTING.md` or any other, and the
rules of the check's standard. A breach of one has three ways out: fix it,
exempt it for one pull request, or change the rule.

An exemption:

- is made only where the user asks. Declining a finding that the change breaks a
  guide is asking for one. The user is then asked only for a reason, if they
  gave none.
- is recorded in the pull request's description, never in a decision record or a
  guide
- is prominent there, marked ⚠️ **EXEMPTIONS**, so that the reviewer can't miss
  it
- says which rule it's from, who asked for it and why
- covers only what it names, in that pull request alone. Once merged, it's still
  a breach.

[Keep control](keep-control.md#only-the-user-merges) says what accepts one, and
[review-trust](review-trust.md) when a review passes it.

Anything meant to last changes the rule, and only where the user asks:

- **A guardrail:** an exclusion under it, in a pull request that changes only
  the guardrails.
- **Another guide:** an exception beside the rule, which is then part of it.
- **The check's standard:** a
  [rule of the repository's own](#a-repositorys-own-rule).

### A repository's own rule

A repository can record a rule of its own, only where the user asks. It does one
of two things:

- replaces a rule in the check's standard
- says that something else a check raises, such as a security risk, is
  deliberate

For either:

- Where it goes depends on whether the repository keeps decision records:
  - **Where it does:** in a decision record, unless its guidance says otherwise.
  - **Everywhere else:** in the guide that covers it, or in `AGENTS.md` if there
    is none, such as no `TESTING.md`.
- If a repository starts keeping records later, rules already in its guides or
  `AGENTS.md` still count. Only new ones go in decision records.
- It says who chose it and why.
- A replacement says which rule it replaces and what's done instead. A review or
  check accepts it only if it says both.
- A rule that calls a point deliberate says what it covers, and that it's
  deliberate. A check accepts it only if it says both.
- It covers only what it names.
- Calling a point deliberate can't excuse a breach of a guardrail or another
  guide, or a disagreement with a spec or decision. Change the rule, spec or
  decision instead.
- Later reviews and checks count it only from the default branch.
- It's ended only where the user asks.
- [Health checks](health-checks.md) says which failure nothing recorded excuses.

### Defaults

Each applies only where the repository keeps records and its guidance doesn't
say.

#### Which choices need a record

A choice needs one only where all of these hold:

- **It would get undone:** someone who didn't know the reason would plausibly
  reverse it or work against it.
- **That would be costly:** it would weaken safety or people's control, break
  what people rely on, or mean reworking several parts.
- **The reason has no better home:** try a guardrail, a spec, a guide, then a
  comment beside the code.

A file format, folder name, default, log level, tool swap or small behaviour
change doesn't normally need one. In doubt, there's no record, and the
description names the choice so that the user can ask for one.

The user's word wins, whether they ask for a record or go without. A
[repository's own rule](#a-repositorys-own-rule) doesn't have to pass this test.

#### Statuses and the archive

| Status       | Meaning                                                    |
| ------------ | ---------------------------------------------------------- |
| `proposed`   | Waiting to be agreed                                       |
| `accepted`   | Agreed. Only this one binds                                |
| `superseded` | Another record replaced it or took it in                   |
| `deprecated` | Dropped, with nothing in its place                         |
| `declined`   | Proposed, and turned down                                  |
| `not-needed` | Never needed a record, and says where its reason now lives |

- Marking a record `not-needed` doesn't reverse the choice. Its reason has to be
  in the better home by the time that change merges.
- Records that are superseded, deprecated, declined or not needed live in an
  `archive/` directory beside the others. They keep their ID and file name, and
  are kept to read.
- The change that gives a record one of those statuses moves it there, and
  updates the links to it.

#### Writing and finding records

- The pull request that makes a choice records it. An agent drafts the record
  unasked and marks it `accepted`, and approving and merging accepts it.
- A record says what we do and why, clearly enough that two people would follow
  it the same way.
- A record that gives no status counts as accepted.
- A decision covers a change that touches the paths it names, or the behaviour
  it's about.

#### Making a change

- A change, or a fix for a finding, keeps to the decisions that bind and cover
  it.
- Where a request goes against one, that part waits until the user chooses:
  - **One-off:** the decision stands. The review still raises a finding, which
    is the user's to decline.
  - **Reversal:** a new record replaces the old one, which is marked
    `superseded`. If nothing replaces it, it's marked `deprecated`, with the
    reason.
- The description says where the user chose a one-off or to go without a record,
  and where they asked to end a decision.
- Where a decision disagrees with a spec that binds, the user is asked.
- A change that makes a record untrue without reversing it, such as by moving a
  file it names, corrects those facts.
- A `stream` "do N" change can correct a record, but not add or end one unless
  the user asks.

#### Reviewing a change

- A record that the change adds or edits is under review with it.
- Each of these is a **RECOMMEND** finding:
  - the change goes against a decision, or ends one, and isn't a
    [reversal](#reversals) that passes
  - it makes a choice that needs a record and has none
  - it makes a record untrue and doesn't correct it
- A missing record isn't a finding where the review can't tell whether one is
  needed. Nor is it where the description says that the user chose to go
  without, and the branch isn't from a fork.
- A finding is open until it's fixed, the user declines it, or a change to the
  decision that settles it is merged. Where the change also breaks a guide,
  declining that is an [exemption](#exemptions).

#### Checking a repository

`/check alignment` suggests a fix for each decision that's vague, out of date or
in conflict, and each choice that needs a record and has none. The user decides
whether the record or the code is wrong.

### In this repository

These apply here alone:

- [The decision log](../../decisions/README.md) is our own guidance, which the
  skills follow like any other repository's. It links to the defaults rather
  than repeating them.
- `make lint` fails where:
  - a record's front matter is wrong
  - a link in a record is broken
  - a `scope` path of an accepted decision matches no file
  - a record's status doesn't match its folder
  - two records have the same ID, archived ones included

## Out of scope

- Imposing a format, or suggesting that a repository starts keeping records.
- Writing, rewriting or moving records unasked, beyond what a change needs.

## Success

An agent keeps to a repository's guides and decisions without being told them.
Each holds until it's changed, apart from any pull request exempted from a
guide. Both need the user's say. A repository that keeps no decision records
isn't asked to start.
