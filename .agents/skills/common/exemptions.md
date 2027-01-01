# Exemptions

An exemption is from one of the repository's guides, such as a guardrail or its
voice. This page says how one is made, accepted and recorded, and how a check
judges one. The skills follow this page rather than saying it again.

[Fixed exemptions](fixed-exemptions.md) says when a change may end the record of
one.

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
- A repository's `GUARDRAILS.md` may require every exemption from it to be on
  the default branch first. Read that there. Where it does, record each as it
  says, in a PR that [merges first](#for-good).
- Any other, for this change alone, goes only in the description. Don't draft a
  decision record for it unless the user asks.
- Where the PR makes one, the [description's](pr-description.md#writing-it)
  Handover MUST start with it, marked ⚠️ **EXEMPTIONS** so that the reviewer
  can't miss it:

  ```markdown
  ⚠️ **EXEMPTIONS** The rule, where, who asked for it and why. It ends when what it covers is fixed, or the rule is changed, and how. It is for this change alone, or long standing. Where it is recorded outside this description, link it here: for a guardrail, in a PR that merges first.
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
- **Everywhere else:** add it to the guide, beside the rule it's from.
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
- One from a guardrail that has to be on the default branch first, as
  [Making one](#making-one) says, is recorded by a guardrails PR. Until it
  merges, don't post that reply. The finding is waiting on that PR, so say so
  and leave it open.
- Where the description isn't
  [yours to change](pr-description.md#whose-you-may-change), give the user the
  entry to add. Don't post that reply until it's there, and leave the finding
  open.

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
