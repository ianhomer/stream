# Decision log

Why things are the way they are, one decision per file.

The [shared defaults](../../.agents/skills/common/decisions.md#defaults) say
which choices need a record, how records guide a change or review, and when one
moves to the [archive](archive). This page adds only what's our own.

A review here doesn't pass a
[reversal](../../.agents/skills/common/decisions.md#reversals) yet. It judges
only by the rules on the default branch, as
[STR011](STR011-judge-a-pr-by-the-rules-on-the-default-branch.md) says.

## Format

A record is in `STR<nnn>-<title>.md`, with the next number, counting the
archived ones. Its front matter has:

- `id`: `STR<nnn>`
- `status`: one of the
  [default statuses](../../.agents/skills/common/decisions.md#statuses-and-the-archive)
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
[specs do](../specs/README.md#work-item-ids), unique within the record.
