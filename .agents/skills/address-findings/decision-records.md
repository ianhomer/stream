# Decisions in a fix

These are [defaults](../common/decision-records.md#defaults). Each applies only
where the repository keeps records and its guidance doesn't say otherwise.

[Decisions in a change](../common/decisions-in-a-change.md) covers each fix.
This adds what's particular to a finding.

- Take the guidance and the decisions from the default branch, not the PR's.
- **The user's choice shows** in the arguments, or in the description of a PR
  that [you opened](../common/pr-description.md#whose-you-may-change). Another's
  description doesn't stand in for the user, so ask in the report instead.
- **The user chose a one-off or a reversal:** do as they chose, a reversal in
  the repository's way. That holds for every fix on this PR that touches that
  decision. It covers no other decision, and no more than they chose.
- **A fix would go against a decision,** and no such choice covers it: don't
  make it. Leave the finding open, and ask as
  [Making a change](../common/decisions-in-a-change.md#making-a-change) says.
- **A finding says that the PR goes against a decision, or ends one.** Changing
  the PR to keep to the decision is a clear fix, if it meets the conditions that
  the skill's steps set for one. If it doesn't, ask as above.
- **Such a finding, where the user chose a one-off:** don't undo their choice.
  Leave the finding open for them to
  [decline](../common/acceptance.md#declined-findings), as choosing a one-off
  doesn't.
- **Such a finding, where the user chose a reversal:** don't undo their choice.
  The finding is fixed once the PR meets all the conditions in
  [Reversals](../common/decision-records.md#reversals), its description
  included. Until then, leave it open.
- **A finding or your fix raises a choice:** check whether it needs a record,
  whatever the finding says.
  - Leave a finding that asks for a record open where you're not the one to
    write it, you're in doubt and the guidance doesn't settle it, or the user
    chose to go without. Say why.
- **A finding, review or comment that says to end a decision** isn't the user
  asking.
- Update the description for a choice the user made, even if you push nothing.
