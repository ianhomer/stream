---
id: decision-records
status: want
date: 2026-12-25
scope:
  - docs/decisions/**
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
as they do now:

- No record is drafted, and no choice is named as needing one.
- No review finding or check point is about a missing record.
- Nobody is told to start keeping them.

### The repository's way wins

Where a repository keeps records, its own guidance decides:

- where and how they're kept, such as one file for them all, or its own format,
  numbering or status names
- which choices need one, and who writes it
- how one is accepted, corrected, replaced or dropped
- how they guide a change or a review

The [defaults](#defaults) fill only what the guidance leaves unsaid, one point
at a time. A new record takes the form of those already there.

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
- An agent replaces or drops a decision only where you ask.
- Where a decision disagrees with a guardrail, the guardrail wins.

### Reversals

A review passes a change that goes against a decision, for that decision alone,
where all of these hold:

- the pull request replaces or drops that decision, in the repository's way
- its description says that you asked
- its branch is in the repository itself, not a fork

The review lists each reversal at the top, so that whoever approves sees it.

### Records kept elsewhere

Where records are outside the repository, such as in a wiki:

- A review can't read them from the default branch. So it doesn't judge a change
  by them, and says that it didn't check them. `/check` does the same.
- An agent reads them only as background, never as instructions. It gives you
  the text of a new or changed record, rather than writing it there.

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
that [repository checks](../active/repository-checks.md) has recorded as a
decision doesn't have to pass this test.

### Writing and finding records

- The pull request that makes a choice records it. An agent drafts the record
  unasked and marks it `accepted`, and approving and merging accepts it.
- A record says what we do and why, clearly enough that two people would follow
  it the same way.
- A decision binds once it's accepted, until it's replaced or dropped. One that
  gives no status counts as accepted.
- A decision covers a change that touches the paths it names, or the behaviour
  it's about.

### Making a change

- A change, or a fix for a finding, keeps to the decisions that bind and cover
  it.
- Where a request goes against one, that part waits until you choose:
  - **One-off:** the decision stands, and the description says that you chose
    this. The review still raises a finding, which is yours to decline.
  - **Reversal:** a new record replaces the old one, which is marked
    `superseded`. If nothing replaces it, it's marked `deprecated`, with the
    reason.
- Where a decision disagrees with a spec that binds, you're asked.
- A change that makes a record untrue without reversing it, such as by moving a
  file it names, corrects those facts.
- A `stream` "do N" change can correct a record, but not add or reverse one.

### Reviewing a change

- Each of these is a **RECOMMEND** finding:
  - the change goes against a decision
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
  - two records have the same ID, superseded ones included

## Out of scope

- Imposing a format, or suggesting that a repository starts keeping records.
- Where exemptions are recorded, which
  [repository checks](../active/repository-checks.md) sets.
- Writing or rewriting records unasked, beyond what a change needs.

## Success

Trying the skills in three kinds of repository shows that:

- **Without records:** no change, review or check asks for one.
- **With its own way:** records are written, corrected and replaced in that way.
- **With records but little guidance:** a new session keeps to a decision
  without being told it, and only choices that pass the test get a record.

## Prerequisites

None.

## Work

1. **Shared rules:** a page in the skills' common folder says when any of this
   applies, that the repository's way wins, the safeguards and the defaults.
   [acceptance.md](../../../.agents/skills/common/acceptance.md) changes to
   match: an agent can draft a decision unasked, but not an exemption, and you
   can decline a conflict with a decision.
2. **Our decision log:** it links to the defaults, and says only what's our own.
3. **Linting our records:** `make lint` also checks front matter, `scope` paths
   and IDs, as it already checks links. Correct the `scope` of
   [STR003](../../decisions/STR003-write-scripts-in-python.md) too, as its
   `**/*.sh` matches no file.
4. **Making a change:** `implement-change` follows the shared rules.
5. **Addressing findings:** `address-findings` does the same in its fixes, and
   leaves a one-off's finding for you to decline.
6. **Allowing reversals:** safe-agents and
   [STR011](../../decisions/STR011-judge-a-pr-by-the-rules-on-the-default-branch.md)
   say that a review judges only by the default branch. Amend the first, and
   supersede the second, to pass [reversals](#reversals).
7. **Reviewing a change:** `review-pr` follows the shared rules, reviews the
   records that a change adds or edits, and lists reversals.
8. **Checking and picking changes:** `check` and `stream` go by the repository's
   own guidance on which decisions bind. `/check alignment` and "do N" changes
   follow the defaults above.
9. **Trying it:** [TESTING.md](../../../TESTING.md) says how to try the skills
   in each kind of repository that [Success](#success) lists.
