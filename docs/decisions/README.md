# Decision log

Why things are the way they are, one decision per file.

The [shared defaults](../../.agents/skills/common/decision-records.md#defaults)
say which choices need a record and when one moves to the [archive](archive).
The pages for [a change](../../.agents/skills/common/decisions-in-a-change.md)
and [a review](../../.agents/skills/review-pr/decision-records.md) say how
records guide each. This page adds only what's our own.

## Format

A record is in `STR<nnn>-<title>.md`, with the next number, counting the
archived ones. Its front matter has:

- `id`: `STR<nnn>`
- `status`: one of the
  [default statuses](../../.agents/skills/common/decision-records.md#statuses-and-the-archive)
- `date`: when it was decided
- `scope`: the paths it applies to
- `supersedes`: the `id` of the record it replaces or takes in, if any. For more
  than one, give a list, such as `[STR001, STR004]`.
- `tags`: words to search by

Then give it these sections, under a title that states the decision, written as
[VOICE.md](../../VOICE.md) says:

- **Context:** what led to it.
- **Decision:** what we do.
- **Consequences:** what follows from it, good and bad.
- **Rejected alternatives:** what else we considered, and why not.

Where a record lists work items, give them IDs as
[a `wip` spec does](../specs/README.md#work-item-ids), so that they don't
change, unique within the record.
