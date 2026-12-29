# Decision log

Why things are the way they are, one decision per file.

When one is superseded, set its `status` to `superseded` and move it to
[superseded](superseded).

To add one, create `STR<nnn>-<title>.md` with the next number, counting the
superseded ones. Its front matter has:

- `id`: `STR<nnn>`
- `status`: `proposed`, `accepted`, `deprecated` or `superseded`
- `date`: when it was decided
- `scope`: the paths it applies to
- `supersedes`: the `id` it replaces, if any
- `tags`: words to search by

Then give it these sections, under a title that states the decision, written as
[VOICE.md](../../VOICE.md) says:

- **Context:** what led to it.
- **Decision:** what we do.
- **Consequences:** what follows from it, good and bad.
- **Rejected alternatives:** what else we considered, and why not.

Where a record lists work items, give them IDs as
[specs do](../specs/README.md#work-item-ids), unique within the record.
