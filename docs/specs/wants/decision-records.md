---
id: decision-records
status: want
date: 2026-12-25
scope:
  - docs/decisions/**
  - AGENTS.md
  - .agents/skills/**
  - packages/stream/lint.py
tags: [decisions, skills, check]
---

# Let recorded decisions guide changes

## Need

The reasons behind a choice are lost once the conversation ends, so an agent can
undo it or solve the same problem another way. As the code moves on, some
records stop being true, and an agent follows them just as faithfully.

## Requirements

### What's recorded

- A choice needs a record where all of these hold:
  - it guides later changes, beyond the one that makes it
  - there was a reasonable alternative
  - the code, a guide or a spec doesn't already show why
- A default, a log level or a small behaviour change never needs one.
- Your word wins on whether there's a record. You can ask for one whatever the
  choice, or go without one.
- An exemption, or a rule of the repository's own, that
  [repository checks](../active/repository-checks.md) has recorded as a decision
  doesn't have to pass this test.
- A record says enough to act on: what we do, and why. It's vague where two
  people could follow it differently. An agent judges both.

### Making a record

- The pull request that makes a choice also records it. An agent drafts the
  record without being asked, and lists it prominently in the description.
- Where an agent can't tell whether a choice needs a record, it writes none. The
  description names the choice, so that you can ask for one.
- Where you go without a record that a choice needs, the description says so.
- Approving and merging that pull request accepts the decision.

### Which decisions bind

- Only an accepted decision on the default branch binds. One that's `proposed`,
  `deprecated` or `superseded` doesn't, and is still there to read.
- Where a decision disagrees with a guardrail, the guardrail wins. Where it
  disagrees with a spec that binds, you're asked.
- For any part of the repository, you can find the decisions that cover it, by
  path or by behaviour.
- A repository's `AGENTS.md` says where its decisions are. Its own guide to them
  says how to find them, and which bind.
- Without a guide, a record binds unless it says that it isn't accepted. It's
  matched to a change by what it's about.
- A repository without decision records works as it does now.

### Keeping to decisions

- A change is made with the decisions that bind and cover it, fixes for a
  review's findings included.
- Where a request goes against one, you're told. That part isn't made until you
  say you still want it, or the decision is replaced.
- Only you can reverse a decision. The pull request that does so adds a new
  record that supersedes the old one, and its description says that you asked.
- A change can make an accepted record untrue without reversing it, such as by
  moving a file it names. The same pull request then corrects the facts in it.

### Reviewing a change

- A review judges a change by the decisions that bind, so that it can't loosen
  them. The one exception is a [reversal](#reversing-a-decision).
- A record that the change adds or edits is under review with it.
- Each of these is a **RECOMMEND** finding:
  - the change goes against a decision
  - it makes a choice that needs a record and has none
  - it makes a record untrue and doesn't correct it
- A missing record isn't a finding where either of these holds:
  - the review can't tell whether the choice needs one
  - the description says that you chose to go without one, and the branch is in
    the repository itself, not a fork
- The finding is open until it's fixed, you decline it, or a change to the
  decision that settles it is merged. Declining isn't enough where the change
  also breaches a guardrail or another guide.

### Reversing a decision

- Going against a decision isn't a finding where all of these hold:
  - the pull request adds the record that supersedes that decision
  - its description says that you asked for the reversal
  - its branch is in the repository itself, not a fork
- This covers only the decision that the new record supersedes, not any other.
- The review lists each reversal at the top, so that whoever approves sees it.
- The new record is still under review. Only approving and merging the pull
  request accepts it.

### Checking records

- `/check alignment` shows which decisions that bind are vague, incomplete, out
  of date or in conflict, with a suggestion for putting each right. You decide
  what to do, and whether the record or the code is wrong.
- It also shows choices already made that need a record and have none.
- In this repository, `make lint` fails where:
  - a record's front matter is wrong
  - a link in a record is broken
  - a `scope` path of an accepted decision matches no file
  - two records have the same ID, superseded ones included

## Out of scope

- A record for every choice.
- Requiring a repository to keep decision records.
- Writing records unasked for choices made before a change.
- Rewriting records unasked, beyond correcting facts that a change makes untrue.
- Linting the records of other repositories.

## Success

- A new session keeps to a recorded decision without being told it.
- A choice that needs a record has one once its pull request merges, unless you
  chose otherwise.
- A record that a change makes untrue is corrected by that change.

## Prerequisites

None.

## Work

1. **Decision guide:** the [decision log](../../decisions/README.md) also
   covers:
   - which choices to record
   - when a decision is accepted, and which bind
   - when a record says enough to act on
   - how to find the decisions for a part of the repository
   - when to correct a record, supersede it or deprecate it
2. **Linting records:** `make lint` also checks front matter, `scope` paths and
   IDs, as it already checks links.
   [STR003](../../decisions/STR003-write-scripts-in-python.md) has a `scope` of
   `**/*.sh`, which matches no file, so correct that too.
3. **Shared rules:** the pages that skills share say which choices to record,
   which decisions bind, what wins in a conflict and when to correct one.
   [acceptance.md](../../../.agents/skills/common/acceptance.md) changes too:
   - An agent can draft a decision unasked. It still can't add an exemption
     unasked.
   - Declining a finding is enough for a conflict with a decision, as it is for
     a spec.
4. **Making a change:** `implement-change` keeps to the decisions that cover the
   change, and says where the request goes against one. It records a choice that
   needs it, and corrects a record that the change makes untrue. The description
   says where:
   - you asked to reverse a decision
   - it's in doubt whether a choice needs a record
   - you chose to go without a record
5. **Addressing findings:** `address-findings` does the same in its fixes, and
   updates the description to match.
6. **Reviewing a change:** `review-pr` finds the decisions that cover the
   change, and raises the three findings above. It lists reversals at the top,
   and raises no finding for:
   - a reversal that meets the conditions above
   - a choice where it's in doubt whether it needs a record
   - a choice that the description says you left without a record
7. **Checking records:** `/check alignment` also finds vague and incomplete
   records. It reports a choice as unrecorded only where it needs a record.
