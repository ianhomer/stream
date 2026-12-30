---
id: STR015
status: not-needed
date: 2026-12-26
scope:
  - packages/stream/step_log.py
  - .agents/skills/
tags: [harness, logging, sandbox]
---

# Log the skills' steps to a JSON Lines file

This choice still holds, but never needed a record. Its reason is now in
[`step_log.py`](../../../packages/stream/step_log.py).

## Context

We want to follow the skills' progress, and later check that they took their
steps in order. See the [track work spec](../../specs/active/track-work.md).
Several agents and scripts can run at once, and the log must not depend on one
harness.

## Decision

A step is logged if its level (`debug`, `info`, `warn` or `error`, lowest first)
is `STREAM_LOG_LEVEL` or above, which is `info` if unset or unrecognised. Every
step is logged at `info` today.

Everything logs to one file, `steps.jsonl`, in the folder that `STREAM_LOG_DIR`
names, by default `~/.local/state/stream`. Each line is one event, as a JSON
object whose values are all strings:

```json
{"time": "2026-12-26T10:00:00.000Z", "repo": "app", "branch": "feat/a", "pr": "7", "skill": "", "step": "push", "status": "done", "note": "", "level": "info"}
```

[`step_log.py`](../../../packages/stream/step_log.py) alone writes it. For each
line it:

1. opens the file to append
2. takes an exclusive `flock`
3. takes the time
4. writes the line with one `write`
5. closes the file

Non-printable characters in values are replaced, and long values are cut.

A step is a name, not a number, which shifts when a skill is edited.

Showing the log skips a line that isn't a JSON object, reads a value that isn't
a string as empty, and cleans the rest again.

Scripts log what they change, with no `skill`. An agent logs a step itself, with
`steps.py`, only where no script runs.

## Consequences

- Two sessions on the same pull request show as one timeline.
- It's a record, not proof.
- A step taken while logging is off can't be seen later.
- An agent runs one more command for each step that no script does.
- A sandbox needs to write to the folder, and a sandboxed agent may use a
  different folder from your own shell.
- The lock is only reliable on a local disk.
- The file grows until you delete it.
- Entries in an old `steps.csv` are no longer shown. We don't move them.

## Rejected alternatives

- CSV without a header: readers have to know the column order, and to avoid
  quoting we replaced commas in values. `steps.py show` already gives a form
  that is easy to read.
- Reading a harness's transcripts: works for one harness only, and infers steps
  from commands.
- A session column: repository, branch and pull request are enough to group
  lines.
- Relying on append mode alone: nothing guarantees that lines don't mix.
