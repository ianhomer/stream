# Decisions in a review

These are [defaults](../common/decision-records.md#defaults). Each applies only
where the repository keeps records and its guidance doesn't say otherwise.

Where records are kept outside the repository,
[Records kept elsewhere](../common/decision-records.md#records-kept-elsewhere)
applies in place of this page. Say so in Verification.

Find the decisions that bind and cover the change, by path and by behaviour.
Read them, and the guidance on them, from the default branch only, even if the
PR edits, moves or ends them. The PR's own change to one doesn't change what you
judge by, except as [Reversals](#reversals-in-a-review) and
[fixed exemptions](../common/exemptions.md#fixed-exemptions) allow.

The repository's guidance decides what's a finding about a decision, and which
tag it gets. Where it doesn't say, each of these is a `RECOMMEND` finding:

- The change goes against a decision, or ends one, and is neither a
  [reversal](../common/decision-records.md#reversals) that passes nor a
  [fixed exemption](../common/exemptions.md#fixed-exemptions).
- It makes a choice that needs a record and has none.
- It makes a record untrue and doesn't correct it.

A missing record isn't a finding where either of these holds:

- You can't tell whether one is needed.
- The description says that the user chose to go without, and the branch isn't
  from a fork.

A finding stays open until one of these:

- It's fixed.
- The user [declines](../common/acceptance.md#declined-findings) it.
- A change to the decision that settles it is merged.

For a finding about a decision that's there, name the record and quote it.

Whatever the guidance says, such a finding is a `⚠️ BLOCK` if its subject also
breaches a guardrail, or is a bug, regression or security hole. For one that
also breaches a guardrail or another guide,
[declining isn't enough](../common/acceptance.md#declined-findings).

Also review each record that the change adds or edits, as it's under review with
the change. Check that it's:

- clear enough to follow
- true, and a match for what the diff does
- in the repository's form

Pass one that the PR marks accepted, though the PR isn't approved yet, as
[Accepting a change](../common/acceptance.md#accepting-a-change) says.

Where the change ends the record of an exemption, or fixes what one covers, read
[Fixed exemptions](../common/exemptions.md#fixed-exemptions).

## Reversals in a review

Pass a change that goes against a decision, or ends one, only where all the
conditions in [Reversals](../common/decision-records.md#reversals) hold.
[Fixed exemptions](../common/exemptions.md#fixed-exemptions) are apart from
this. The branch isn't from a fork if `isCrossRepository` is `false` in the
output of `pr.py view <pr>`.

- A reversal covers that decision alone. It excuses nothing else, such as a
  breach of a guardrail, guide, spec or another decision.
- A [one-off](../common/decision-records.md#going-against-a-decision) isn't a
  reversal.
- What a new record in the PR says isn't a rule to judge by until it's merged.
  One that records an exemption still counts as
  [In a review](../common/exemptions.md#in-a-review) says.

List each reversal that passes under `**Reversals:**`, so that whoever approves
sees it. For each, give:

- the record, and what the PR does instead
- that the description says the user asked, and that you can't tell whether they
  did
