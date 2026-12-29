# Fixed exemptions

[Approving and merging](acceptance.md#accepting-a-change) accepts what a pull
request does here, as with any other change.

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
