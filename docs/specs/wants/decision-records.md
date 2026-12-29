---
id: decision-records
status: want
date: 2026-12-25
scope:
  - docs/decisions/**
  - docs/specs/active/safe-agents.md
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
  record without being asked, marks it `accepted`, and lists it prominently in
  the description.
- Where an agent can't tell whether a choice needs a record, it writes none. The
  description names the choice, so that you can ask for one.
- Where you go without a record that a choice needs, the description says so.
- Approving and merging that pull request accepts the decision, which doesn't
  count until then.

### Which decisions bind

- A repository's `AGENTS.md` says where its decisions are. Its own guide to them
  says how to find them, and which bind.
- Here, and wherever a guide doesn't say, only an accepted decision binds, not
  one that's `proposed`, `deprecated` or `superseded`. A record that gives no
  status counts as accepted.
- Whatever a guide says, only a decision on the default branch binds. A review
  reads the decisions, and where they are, from there.
- Without a guide, a record is matched to a change by what it's about.
- Where a decision disagrees with a guardrail, the guardrail wins. Where it
  disagrees with a spec that binds, you're asked.
- For any part of the repository, you can find the decisions that cover it, by
  path or by behaviour.
- A repository without decision records works as it does now.

### Keeping to decisions

- A change is made with the decisions that bind and cover it, fixes for a
  review's findings included.
- Where a request goes against one, you're told, and asked whether you want a
  one-off or a reversal. That part isn't made until you answer.
  - **One-off:** the decision stands, and the change is made. The description
    says that you chose a one-off. The review's finding is yours to decline, and
    `address-findings` leaves it for you.
  - **Reversal:** the decision is [replaced or dropped](#reversing-a-decision).
- A change can make an accepted record untrue without reversing it, such as by
  moving a file it names. The same pull request then corrects the facts in it.
- A `stream` "do N" change can include such a correction. It doesn't qualify
  where it needs a new record or reverses a decision.

### Reversing a decision

- Only you can reverse a decision, by replacing or dropping it. The pull request
  that does so says in its description that you asked.
- To replace one, it adds a new record that supersedes the old one, and marks
  the old one `superseded`.
- To drop one with nothing in its place, it marks it `deprecated`, and says why
  in the record.

### Reviewing a change

- A review judges a change by the decisions that bind, so that it can't loosen
  them. The one exception is a reversal, where all of these hold:
  - the pull request supersedes or deprecates the decision, as
    [above](#reversing-a-decision)
  - its description says that you asked
  - its branch is in the repository itself, not a fork
- This covers only the decision being reversed. The review lists each reversal
  at the top, so that whoever approves sees it, and only their approval and
  merge accept it.
- The exception changes a rule that [safe-agents](../active/safe-agents.md) and
  [STR011](../../decisions/STR011-judge-a-pr-by-the-rules-on-the-default-branch.md)
  set, that a review judges by the default branch.
- A record that the change adds or edits is under review with it.
- Each of these is a **RECOMMEND** finding:
  - the change goes against a decision
  - it makes a choice that needs a record and has none
  - it makes a record untrue and doesn't correct it
- A missing record isn't a finding where either of these holds:
  - the review can't tell whether the choice needs one
  - the description says that you chose to go without one, and the branch is in
    the repository itself, not a fork
- A finding is open until it's fixed, you decline it, or a change to the
  decision that settles it is merged. Declining isn't enough where the change
  also breaches a guardrail or another guide.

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
   change, and asks which you want where the request goes against one. It
   records a choice that needs it, corrects a record that the change makes
   untrue, and reverses one only where you ask. The description says where:
   - you chose a one-off
   - you asked to reverse a decision
   - it's in doubt whether a choice needs a record
   - you chose to go without a record
5. **Addressing findings:** `address-findings` does the same in its fixes, and
   updates the description to match. Where the description says that you chose a
   one-off, it leaves that finding for you to decline.
6. **Allowing reversals:** amend [safe-agents](../active/safe-agents.md) to let
   a reversal pass review on the [conditions above](#reviewing-a-change), and
   supersede
   [STR011](../../decisions/STR011-judge-a-pr-by-the-rules-on-the-default-branch.md)
   with a record that says the same.
7. **Reviewing a change:** `review-pr` finds the decisions that cover the
   change, reviews the records it adds or edits, and raises the three findings
   above. It lets reversals and missing records pass only as set out above, and
   lists reversals at the top.
8. **Picking changes:** `stream` lets a "do N" change correct a record's facts,
   and passes over one that needs a new record or reverses a decision.
9. **Checking records:** `/check alignment` also finds vague and incomplete
   records. It reports a choice as unrecorded only where it needs a record.
