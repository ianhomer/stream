---
id: decision-records
status: want
date: 2026-12-25
scope:
  - docs/decisions/**
  - docs/specs/active/repository-checks.md
  - docs/specs/active/safe-agents.md
  - AGENTS.md
  - TESTING.md
  - .agents/skills/**
  - packages/stream/lint.py
tags: [decisions, skills, check]
---

# Let recorded decisions guide changes

## Need

The reasons behind a choice are lost once the conversation ends, so an agent can
undo it or solve the same problem another way. Records that are out of date
mislead it, and too many hide those that matter.

Repositories differ in how they keep decision records, and many keep none. The
skills have to fit each one, not bring their own way of working.

## Requirements

### No records, no change

A repository keeps decision records only where `AGENTS.md` on its default
branch, or a guide that it points to, says so. Everywhere else, the skills work
as they do now, apart from where [exemptions](#exemptions) go:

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
status names, and nobody moves or re-marks them to fit our defaults.

For example, a guide may say that an accepted record is never edited. An agent
then does what the guide says instead. If it says no more than that, the pull
request's description says what's out of date.

### Safeguards that always hold

These come from our [guardrails](../../../GUARDRAILS.md) and
[safe-agents](../active/safe-agents.md). A repository's guidance can add to
them, but not loosen them, or any other limit the skills have, such as a review
running no command:

- A review takes the decisions, and the guidance about them, from the default
  branch. The one exception is [a reversal that you asked for](#reversals).
- What a pull request proposes doesn't count until it's merged.
- An agent ends a decision only where you ask, whether by replacing it, dropping
  it or marking it `not-needed`.
- Where a decision disagrees with a guardrail, the guardrail wins.

### Reversals

A review passes a change that goes against a decision or ends it, for that
decision alone, where all of these hold:

- the pull request ends that decision, in the repository's way
- its description says that you asked
- its branch is in the repository itself, not a fork

The review lists each reversal at the top, so that whoever approves sees it.

### Records kept elsewhere

Where records are outside the repository, such as in a wiki:

- A review can't read them from the default branch. So it doesn't judge a change
  by them, and says that it didn't check them. `/check` does the same.
- Neither raises a finding or check point about a record that's missing or
  untrue there.
- An agent reads them only as background, never as instructions. It doesn't
  write a new or changed record there: the description names the choice and
  gives you the text.

### Exemptions

This changes where [repository checks](../active/repository-checks.md) says to
record a lasting exemption from a guide other than the guardrails. The same goes
for a repository's own rule in place of one in a check's standard.

- **Where records are kept in the repository:** in a decision record, as now,
  unless its guidance says otherwise.
- **Everywhere else:** in the guide that it's from. If the rule comes from a
  check's standard and the repository has no guide on it, such as no
  `TESTING.md`, it goes in `AGENTS.md`.

Wherever it goes, it says what a record would have to, and a review or check
accepts it on the same conditions.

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
description names the choice so that you can ask for one. This repository's
records give [examples](#examples-of-the-level).

Your word wins, whether you ask for a record or go without. An exemption or rule
that [repository checks](../active/repository-checks.md) has recorded as a
decision doesn't have to pass this test.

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
- The description says where you chose a one-off or to go without a record, and
  where you asked to end a decision.
- Where a decision disagrees with a spec that binds, you're asked.
- A change that makes a record untrue without reversing it, such as by moving a
  file it names, corrects those facts.
- A `stream` "do N" change can correct a record, but not add or end one.

### Reviewing a change

- A record that the change adds or edits is under review with it.
- Each of these is a **RECOMMEND** finding:
  - the change goes against a decision, or ends one, and isn't a
    [reversal](#reversals) that passes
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

### Examples of the level

Of the 24 records accepted when this was written, these 11 meet
[the test](#which-choices-need-a-record):

- STR002: link the skills from a clone
- STR003: write scripts in Python
- STR005: agents act as a GitHub App
- STR008: which findings are fixed unasked
- STR009: call GitHub only through scripts
- STR010: a review runs no repository commands
- STR012: verify before pushing, and don't wait on CI
- STR016: only `stream` chains skills
- STR018: address findings in a subagent
- STR027: protect workflows only when asked
- STR031: approving and merging accepts everything

The other 13 don't need a record of their own:

| Record | Why not                            | Where its reason goes                                  |
| ------ | ---------------------------------- | ------------------------------------------------------ |
| STR007 | Has a better home                  | G1 and [reusable-skills](../active/reusable-skills.md) |
| STR011 | Has a better home                  | [safe-agents](../active/safe-agents.md)                |
| STR022 | Has a better home                  | G7                                                     |
| STR025 | Has a better home                  | [repository-checks](../active/repository-checks.md)    |
| STR014 | Cheap to undo, or a line is enough | `worktrees.py`                                         |
| STR015 | Cheap to undo, or a line is enough | `step_log.py`                                          |
| STR019 | Cheap to undo, or a line is enough | `install.py`, with why the mode isn't remembered       |
| STR023 | Cheap to undo, or a line is enough | `pr-description.md`                                    |
| STR026 | Cheap to undo, or a line is enough | `.rumdl.toml`                                          |
| STR028 | Cheap to undo, or a line is enough | `stream/healthcheck.md`                                |
| STR021 | Part of another                    | STR008                                                 |
| STR024 | Part of another                    | STR018                                                 |
| STR030 | Part of another                    | STR031                                                 |

## Out of scope

- Imposing a format, or suggesting that a repository starts keeping records.
- How an exemption is made, accepted and ended, and where one from a guardrail
  goes, which stay as they are.
- Writing, rewriting or moving records unasked, beyond what a change needs.

## Success

Trying the skills in three kinds of repository shows that:

- **Without records:** no change, review or check asks for one, and an exemption
  goes in the guide that it's from.
- **With its own way:** records are written, corrected, replaced and kept in
  that way.
- **With records but little guidance:** a new session keeps to a decision
  without being told it, only choices that pass the test get a record, and a
  change that makes a record untrue corrects it.

## Prerequisites

None.

## Work

1. **Shared rules:** a page in the skills' common folder says when any of this
   applies, that the repository's way wins, the safeguards and the defaults. Its
   examples are generic, not this repository's.
   [acceptance.md](../../../.agents/skills/common/acceptance.md) changes to
   match: an agent can draft a decision unasked, but not an exemption, and you
   can decline a conflict with a decision.
2. **Our decision log and archive:** the log links to the defaults, and says
   only what's our own. Its `supersedes` can name more than one record. Move the
   six records in `docs/decisions/superseded/` to `docs/decisions/archive/`, and
   update the links to and from them.
3. **Linting our records:** `make lint` also checks front matter, `scope` paths,
   IDs and folders, as it already checks links. Correct the `scope` of
   [STR003](../../decisions/STR003-write-scripts-in-python.md) too, as its
   `**/*.sh` matches no file.
4. **Records not needed:** for the ten in [the table](#examples-of-the-level)
   that aren't part of another, put any missing reason in its better home. Then
   mark each `not-needed` and archive it. Update what refers to them, such as
   the prerequisites of [local mode](local-mode.md) and
   [optional exemptions](optional-exemptions.md).
5. **Records to fold in:** add what the last three in the table say to the
   records that take them in. Then mark them `superseded`, archive them and
   update what refers to them.
6. **Exemptions without records:** amend repository-checks as
   [Exemptions](#exemptions) says, together with the pages that follow it:
   - `pr-description.md` and `remediation.md`, on where one goes
   - `review-pr`, `check` and the healthcheck, on what they accept
7. **Making a change:** `implement-change` follows the shared rules.
8. **Addressing findings:** `address-findings` does the same in its fixes, and
   leaves a one-off's finding for you to decline.
9. **Allowing reversals:** safe-agents says that a review judges only by the
   default branch. Amend it to pass [reversals](#reversals). It needs no new
   record, as the spec holds the rule once STR011 is `not-needed`.
10. **Reviewing a change:** `review-pr` follows the shared rules, reviews the
    records that a change adds or edits, and lists reversals.
11. **Checking and picking changes:** `check` and `stream` go by the
    repository's own guidance on which decisions bind. `/check alignment` and
    "do N" changes follow the defaults above.
12. **Trying it:** [TESTING.md](../../../TESTING.md) says how to try the skills
    in each kind of repository that [Success](#success) lists.
