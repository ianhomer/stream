---
id: STR030
status: accepted
date: 2026-12-27
scope:
  - packages/stream/step_log.py
  - .agents/skills/
supersedes: STR015
tags: [harness, logging, sandbox]
---

# Log the skills' steps to a CSV file, at info level by default

## Context

We want to follow how far the skills have got, as the
[step log spec](../specs/active/step-log.md) says. Several agents and scripts
can run at once, and the log must not depend on one harness.
[STR015](superseded/STR015-log-the-skills-steps-as-csv.md) logged nothing unless
you turned it on.

## Decision

Each step has a level: `debug`, `info`, `warn` or `error`, lowest first. It is
logged if its level is `STREAM_LOG_LEVEL` or above.

- `STREAM_LOG_LEVEL` is `info` if unset, or if it names no level.
- Every step is logged at `info` today.

Everything logs to one file, `steps.csv`, in the folder that `STREAM_LOG_DIR`
names, by default `~/.local/state/stream`. Each line is one event, with no
header:

```text
time,repo,branch,pr,skill,step,status,note,level
```

[`step_log.py`](../../packages/stream/step_log.py) alone writes it:

- For each line it opens the file to append and takes an exclusive `flock`.
- It then takes the time, writes the line with one `write` and closes the file.
- It replaces commas and control characters in values, so nothing is quoted.
- New columns go on the end, so that old logs still read.
- A step is a name, not a number, which shifts when a skill is edited.

Scripts log what they change, with no `skill`. An agent logs a step itself, with
`steps.py`, only where no script runs.

## Consequences

- The file is written without being asked for, and grows until you delete it.
- `warn` or `error` stops logging today, as every step is `info`.
- Two sessions on the same pull request show as one timeline.
- It is a record, not proof.
- A step below the level set can't be seen later.
- An agent runs one more command for each step that no script does.
- A sandbox needs to write to the folder, and a sandboxed agent may use a
  different folder from your own shell.
- The lock is only reliable on a local disk.

## Rejected alternatives

- Off unless turned on: you only find out that you wanted the log afterwards.
- JSON lines: harder to read by eye, for fields that we don't need.
- Reading a harness's transcripts: works for one harness only, and infers steps
  from commands.
- A session column: repository, branch and pull request are enough to group
  lines.
- Relying on append mode alone: nothing guarantees that lines don't mix.
