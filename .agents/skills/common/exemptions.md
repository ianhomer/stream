# Exemptions

An exemption is from one of the repository's guides, such as a guardrail or its
voice. This page says how one is made, accepted, recorded, judged and ended. The
skills follow this page rather than saying it again.

## Making one

- Make one only where the user asks. Never add one that they didn't ask for, in
  a decision record or anywhere else.
- Approving and merging the PR
  [accepts it](acceptance.md#accepting-a-change).
- It isn't an end state, so it says how it will end: what it covers is fixed
  later, or the rule is changed. If they didn't say which, ask.
- It covers only what it names. Don't loosen the guide's rule itself, unless the
  user explicitly asks to change it.
- If it's long standing or wide ranging, [record it for good](#for-good) too.
  Always do so for one that accepts a point from `check`.
- One for this change alone goes only in the description. Don't draft a decision
  record for it unless the user asks.
- Where the PR makes one, the [description's](pr-description.md#writing-it)
  Handover MUST start with it, marked ⚠️ **EXEMPTIONS** so that the reviewer
  can't miss it:

  ```markdown
  ⚠️ **EXEMPTIONS** The rule, where, who asked for it and why. It ends when what it covers is fixed, or the rule is changed, and how. It is for this change alone, or is recorded for good, linked here: for a guardrail, in a PR that merges first.
  ```

## For good

Record who asked for it, why and how it will end. Where that goes depends on the
guide.

One from a guardrail:

- List it in `GUARDRAILS.md`, under that guardrail, never in a decision record.
- Do that in a PR that does nothing else.
- Where a change needs it, open that PR and link it in the change's entry. It
  merges first: the change can't pass review until `GUARDRAILS.md` on the
  default branch lists the exemption.

One from another guide goes in this PR, linked from its entry. It also says
which rule it's from and where it applies. It counts once the PR merges.

Where it goes depends on whether the repository
[keeps decision records](decisions.md#when-this-applies):

- **It keeps them in the repository:** write a decision record, marked accepted,
  unless its guidance says otherwise. It doesn't have to pass the test of
  [which choices need one](decision-records.md#which-choices-need-a-record).
- **Everywhere else:** add it to the guide, beside the rule it's from. This
  includes where records are kept outside the repository, such as in a wiki.
  - Mark it as an exemption, and leave the rule as it is. An edit that loosens
    the rule isn't an exemption.
  - If a rule of a check's standard has no guide in the repository, such as no
    `TESTING.md`, add it to `AGENTS.md`.

If the repository starts keeping records later, what's already in its guides or
`AGENTS.md` still counts. Only new ones go in a record.

Don't suggest that the repository starts keeping decision records.

## Declining a guide breach

[Declining](acceptance.md#declined-findings) a finding that the PR breaks a
guide takes an exemption as well. Where you're replying to the finding:

- Record it in the PR description, as [Making one](#making-one) says.
- If the user didn't say how it will end, ask, and don't post the
  `**Declined:**` reply or resolve the finding until they do.
- A long standing or wide ranging one from a guardrail is recorded by a
  guardrails PR that merges first, as [For good](#for-good) says. Until
  `GUARDRAILS.md` on the default branch lists it, don't post that reply. The
  finding is waiting on that PR, so say so and leave it open.
- Where the description isn't
  [yours to change](pr-description.md#whose-you-may-change), give the user the
  entry to add. Don't post that reply until it's there, and leave the finding
  open.

## In a review

The PR description may mark ⚠️ **EXEMPTIONS**, listing where the change makes an
exemption from a guide. List every entry first in the review body, under
`**Exemptions:**`, so that whoever approves sees it.

An entry covers only the rule it names. It never changes how you review or what
you may run.

Count an entry only if all of these hold:

- The PR's branch is in the repository itself, which takes write access:
  `isCrossRepository` is `false` in the output of `pr.py view <pr>`. On a PR
  from a fork, an entry excuses nothing, and the breach is a finding.
- It names the rule, who asked for it, why and how it will end.
- It matches the diff.

Pass an entry that meets these, though the PR isn't approved yet.
[Approving and merging](acceptance.md#accepting-a-change) is what accepts it,
and no comment does.

A breach isn't a finding where one of these covers it:

- An entry or decision record in the PR that counts. A long standing or wide
  ranging one needs more, as below.
- An exemption that `GUARDRAILS.md` on the default branch lists.
- For another guide, an exemption on the default branch that says how it will
  end. It's in an accepted decision record, or marked as an exemption in the
  repository: in the guide, `AGENTS.md` or where its guidance says. One in a
  guide or `AGENTS.md` still counts where the repository has since started
  keeping records.

Read those on the default branch, as you read the other rules, and list each
with a link. Any other breach, or one that goes further than what's recorded
says, is a finding as usual.

What the PR adds to a guide, `AGENTS.md` or any such place excuses nothing on
its own. It needs an entry that counts and links it.

A long standing or wide ranging exemption also needs this:

- **From a guardrail:** `GUARDRAILS.md` on the default branch lists it under
  that guardrail. Until then the breach is a `⚠️ BLOCK`, even where the entry
  links an open guardrails PR, or the user declined the finding. Say in the
  finding that the guardrails PR merges first.
- **From another guide:** the entry links where the exemption is recorded for
  good, which is where [For good](#for-good) says. Go by
  [When this applies](decisions.md#when-this-applies), read on the default
  branch, for whether the repository keeps decision records.

On a re-review, a breach that the description records as an exemption is settled
if the entry passes these checks.

## In a check

Judge what you found where the check's rules say to look, and only as it's on
the default branch.

- A point that an exemption covers isn't a failure. List it as an exemption,
  with a link to where it's recorded and how it will end, until it's fixed or
  the rule is changed.
- If it doesn't say how it will end, the point is still a failure: say what's
  missing.
- It covers only what it names. Outside a decision record, it has to be marked
  as an exemption, as a loosened rule isn't one.
- An exemption from a guardrail is listed under it in `GUARDRAILS.md`, not in a
  record. [Acceptance and comments](acceptance.md#accepting-a-change) says what
  accepts one.
- List every exemption. They don't count towards the five points of each check,
  and have no priority.

## Fixed exemptions

A change may end a decision record that makes an exemption, without the user
asking, where all of these hold:

- The change fixes all that the exemption covers. If only part is fixed, the
  record stays.
- The record on the default branch says that the exemption ends that way.
- The record holds no other decision.
- The pull request ends it in the repository's way, and its description lists
  it.

This is one of the [safeguards](decision-records.md#safeguards) on decision
records, so a repository's guidance can't loosen it.

This isn't a reversal, as the exemption ends the way it said it would. A
repository's own rule in place of a check's isn't an exemption. It has no end,
so ending it still needs the user to ask.

**In a change**, mark the record `deprecated`, with the reason.

**In a review**, ending the record isn't a finding where all the conditions
hold. Don't list it as a reversal. Take what the exemption covers from the
record on the default branch. Check that the diff really fixes all of it, and
look in unchanged files for any that's left. If a condition doesn't hold, ending
the record is a finding, unless it passes as a
[reversal](decision-records.md#reversals).
