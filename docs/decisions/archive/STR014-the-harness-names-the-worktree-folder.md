---
id: STR014
status: not-needed
date: 2026-12-26
scope:
  - packages/stream/worktrees.py
  - .agents/skills/
tags: [harness, worktrees, sandbox]
---

# The harness names the worktree folder in STREAM_WORKTREES_DIR

This choice still holds, but never needed a record. Its reason is now in
[`worktrees.py`](../../../packages/stream/worktrees.py).

## Context

The skills named `~/.worktrees` themselves. A harness whose sandbox allowed
another folder had no way to say so. The agent tried the named folder, failed,
and could leave a new branch behind.

## Decision

The harness sets `STREAM_WORKTREES_DIR`, an absolute path, and makes it
writable. Worktrees go in `$STREAM_WORKTREES_DIR/<repo>/`, or in
`~/.worktrees/<repo>/` if it's unset or empty.

[`worktrees.py`](../../../packages/stream/worktrees.py) alone works out the
folder. Skills get it from that script, which first checks that a file can be
written there. A relative path or a folder that can't be written to is an error,
with no fallback.

## Consequences

- Any harness that can set an environment variable can choose the folder.
- A skill runs one more command before it adds a worktree.
- Worktrees made before the variable changes stay where they are, and
  `git worktree list` still finds them. Review folders left behind there aren't
  cleared away.
- Review worktrees, which hold unreviewed PR code, go in the chosen folder too.
  What [STR010](../STR010-a-review-runs-no-repository-commands.md) warns about
  `~/.worktrees` applies to it: a tool told to trust it also trusts the PR. The
  script doesn't check this.
- The sandbox also has to allow writes to the main checkout's `.git`, which the
  script doesn't check.

## Rejected alternatives

- An instruction in the harness's own guidance: it competes with the path in the
  skill, and the review script wouldn't see it.
- Falling back to `~/.worktrees`: it hides a wrong setting.
