# Decisions in a change

For making a change, a fix for a finding included.

## Making a change

These are [defaults](decision-records.md#defaults). Each applies only where the
repository keeps records and its guidance doesn't say otherwise.

Where records are kept outside the repository, follow
[Records kept elsewhere](decision-records.md#records-kept-elsewhere) too.

- Before you edit, read each decision that binds and covers the change, and keep
  to it. Look by the paths and the behaviour you'll change, and look again if
  the change grows.
- Where a request or fix goes against one, leave that part undone until the user
  chooses. Ask in the report whether it's a
  [one-off or a reversal](decision-records.md#going-against-a-decision), naming
  the record and quoting what it says.
- Where the arguments show that the user was told of the conflict and chose, do
  as they chose. Say so in the description.
- Where a decision disagrees with a spec that binds, leave what depends on it
  undone. Ask in the report which to follow, naming and quoting both.
- Where the change makes a choice that
  [needs a record](decision-records.md#which-choices-need-a-record), and you're
  to write it, draft it in the same PR.
- Where you're in doubt and draft none, name the choice in the description. Go
  without a record where the user said to, and say so there.
- Where the change makes a record untrue without reversing it, such as by moving
  a file it names, correct those facts in the repository's way.
- End a decision only where the user asked, or where the
  [Safeguards](decision-records.md#safeguards) allow it without. Approving the
  PR [accepts that](acceptance.md#accepting-a-change).
- Where the change fixes what a record exempts, read
  [Fixed exemptions](exemptions.md#fixed-exemptions).
- [In a PR description](decision-records.md#in-a-pr-description) says what to
  say there.
- A change that `stream` picks, as in "do 5", can correct a record, but not add
  or end one.
