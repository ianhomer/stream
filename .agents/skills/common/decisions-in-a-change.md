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
  [Safeguards](decision-records.md#safeguards) allow it without.
- Where the change fixes what a record exempts, read
  [Fixed exemptions](exemptions.md#fixed-exemptions).
- [In a PR description](#in-a-pr-description) says what to say there.
- A change that `stream` picks, as in "do 5", can correct a record, but not add
  or end one.

## In a PR description

[PR description](pr-description.md#guardrails-specs-and-decisions) says how to
list a record that the PR adds, changes or removes. Where the repository keeps
records, also say in the Handover which of these apply:

- **One-off:** the change goes against a decision that still stands, and the
  user chose that. Name the record.
- **Ended decision:** the user asked to end it, or it's a
  [fixed exemption](exemptions.md#fixed-exemptions). Name the record, and say
  which. Approving the PR [accepts it](acceptance.md#accepting-a-change).
- **No record:** a choice has none, as the user chose to go without, records are
  kept elsewhere, or it's unclear whether it needs one. Name the choice, and say
  which.
