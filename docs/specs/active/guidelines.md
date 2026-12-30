---
id: guidelines
status: active
date: 2026-12-30
scope:
  - docs/decisions/**
  - docs/specs/active/repository-checks.md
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

A developer's guardrails, guides and decisions say how to work in a repository.
An agent can lose sight of them, or set one aside to get a change through. When
a change would alter or go against them, you weigh in.

Repositories differ in what they keep, so the skills have to fit each one.

## Requirements

### No records, no change

A repository keeps decision records only where `AGENTS.md` on its default
branch, or a guide it points to, says it keeps them in the repository.
Everywhere else, records change nothing in how the skills work, apart from where
[exemptions](#exemptions) go:

- No record is drafted unasked, and no choice is named as needing one.
- No review finding or check point is about a missing record.
- Nobody is told to start keeping them, even to record an exemption.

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

- A review takes the decisions, and the guidance about them, from the default
  branch. The one exception is [a reversal that you asked for](#reversals).
- What a pull request proposes doesn't count until it's merged.
- An agent ends a decision only where you ask, whether by replacing it, dropping
  it or marking it `not-needed`. The one exception is a
  [fixed exemption](#fixed-exemptions).
- Where a decision disagrees with a guardrail, the guardrail wins.

### Reversals

A review passes a change that goes against a decision or ends it, for that
decision alone, where all of these hold:

- the pull request ends that decision, in the repository's way
- its description says that you asked
- its branch is in the repository itself, not a fork

The review lists each reversal at the top, so that whoever approves sees it.

### Fixed exemptions

A change may end a decision record that makes an exemption, without you asking,
where all of these hold:

- the change fixes all that the exemption covers: if only part is fixed, the
  record stays
- the record on the default branch says that the exemption ends that way
- the record holds no other decision
- the pull request ends it in the repository's way, and its description lists it

This isn't a reversal, as the exemption ends the way it said it would. A
repository's own rule in place of one in a check's standard isn't an exemption.
It has no end, so ending it still needs you to ask.

### Exemptions

Where to record a lasting exemption from a guide other than the guardrails
depends on the repository:

- **Where records are kept in the repository:** in a decision record, as now,
  unless its guidance says otherwise.
- **Everywhere else:** in the guide that it's from. If the rule comes from a
  check's standard and the repository has no guide on it, such as no
  `TESTING.md`, it goes in `AGENTS.md`.

The same goes for a repository's own rule in place of one in a check's standard.

Wherever it goes, it says what a record would have to, and a review or check
accepts it on the same conditions. If a repository starts keeping records later,
what's already in its guides or `AGENTS.md` still counts, and only new ones go
in records.

### Making and accepting an exemption

- An exemption from any of what [repository checks](repository-checks.md) cover,
  a guardrail included, is made only where the user asks. None covers needing no
  check or approval to merge, which those checks always fail. An exemption isn't
  an end state: it says whether what it covers will be fixed later, or the rule
  will be changed.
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

## Defaults

Each applies only where the repository keeps records and its guidance doesn't
say.

### Which choices need a record

A choice needs one only where all of these hold:

- **It would get undone:** someone who didn't know the reason would plausibly
  reverse it or work against it.
- **That would be costly:** it would weaken safety or people's control, break
  what users rely on, or mean reworking several parts.
- **The reason has no better home:** try a guardrail, a spec, a guide, then a
  comment beside the code.

A file format, folder name, default, log level, tool swap or small behaviour
change doesn't normally need one. In doubt, there's no record, and the
description names the choice so that you can ask for one.

Your word wins, whether you ask for a record or go without. An exemption or rule
that [repository checks](repository-checks.md) has recorded as a decision
doesn't have to pass this test.

### Statuses and the archive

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

### Writing and finding records

- The pull request that makes a choice records it. An agent drafts the record
  unasked and marks it `accepted`, and approving and merging accepts it.
- A record says what we do and why, clearly enough that two people would follow
  it the same way.
- A record that gives no status counts as accepted.
- A decision covers a change that touches the paths it names, or the behaviour
  it's about.

### Making a change

- A change, or a fix for a finding, keeps to the decisions that bind and cover
  it.
- Where a request goes against one, that part waits until you choose:
  - **One-off:** the decision stands. The review still raises a finding, which
    is yours to decline.
  - **Reversal:** a new record replaces the old one, which is marked
    `superseded`. If nothing replaces it, it's marked `deprecated`, with the
    reason.
- The record of a [fixed exemption](#fixed-exemptions) is marked `deprecated`,
  with the reason.
- The description says where you chose a one-off or to go without a record, and
  where you asked to end a decision.
- Where a decision disagrees with a spec that binds, you're asked.
- A change that makes a record untrue without reversing it, such as by moving a
  file it names, corrects those facts.
- A `stream` "do N" change can correct a record, but not add or end one.

### Reviewing a change

- A record that the change adds or edits is under review with it.
- Each of these is a **RECOMMEND** finding:
  - the change goes against a decision, or ends one, and is neither a
    [reversal](#reversals) that passes nor a
    [fixed exemption](#fixed-exemptions)
  - it makes a choice that needs a record and has none
  - it makes a record untrue and doesn't correct it
- A missing record isn't a finding where the review can't tell whether one is
  needed. Nor is it where the description says that you chose to go without, and
  the branch isn't from a fork.
- A finding is open until it's fixed, you decline it, or a change to the
  decision that settles it is merged. Declining isn't enough where the change
  also breaches a guardrail or another guide.

### Checking a repository

`/check alignment` suggests a fix for each decision that's vague, out of date or
in conflict, and each choice that needs a record and has none. You decide
whether the record or the code is wrong.

## In this repository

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
Each holds until it's changed, or a change is exempted from it, with your say. A
repository that keeps no decision records isn't asked to start.
