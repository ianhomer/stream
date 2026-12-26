# stream

Skills and agents for [Claude Code](https://claude.com/claude-code) that take a
change from request to a reviewed pull request, while you decide what merges.
Use them in any of your repositories.

## Getting started

You'll need macOS or Linux, Claude Code, Python 3.15, `git` and `gh`, signed in
to GitHub.

1. Clone and install:

   ```bash
   git clone https://github.com/ianhomer/stream.git
   cd stream
   ./install.py
   ```

2. Start a new Claude Code session in a repository of yours.
3. Ask `/check`. It runs your tests and lint, reports what is missing, and
   changes no files.
4. Ask for a small change, such as "fix the typo in the README".

Asking for a change lets the agent commit, push, open a pull request, review it
and turn on auto-merge. **Unless your repository requires the `review` status
check, the pull request may merge before it is reviewed.** `/check stream` shows
what to require.

## What you can ask

| Ask                    | You get                                                |
| ---------------------- | ------------------------------------------------------ |
| For a change           | A branch, a pull request and a review of it            |
| "review PR 12"         | A review, against the repository's `REVIEW.md`         |
| "address the findings" | Clear findings fixed, and questions about the rest     |
| `/check`               | Gaps in guardrails, testing, voice and GitHub settings |
| `/check status`        | Open pull requests, and what needs you                 |
| `/check what next`     | The five changes most worth making                     |
| `/check alignment`     | Where guardrails, specs, decisions and code disagree   |

The guides these read, such as `REVIEW.md` and `TESTING.md`, are yours to add.
None is needed to start.

## Why it works this way

- [Guardrails](GUARDRAILS.md): the purpose, and the limits on any change.
- [Specs](docs/specs/README.md): what we want and why. Start with
  [shipping small, reviewed changes](docs/specs/active/change-workflow.md).
- [Decisions](docs/decisions/README.md): why things are the way they are.

## Install

`./install.py` links the skills and the `pr-reviewer` agent into `~/.claude` (or
`$CLAUDE_CONFIG_DIR`). Run it from a clone on `main`, not from a worktree.

It's safe to run again, for example after a skill is added. It never replaces
anything that's already there, and tells you what it skipped. A `git pull` in
the clone keeps the skills up to date.

## Require your approval

A local agent that uses your GitHub login can act as you. To have merging need
your approval, [set it up to act as a GitHub App](docs/github-app.md), then run
`/check stream` from the agent's session.

## Testing

See [TESTING.md](TESTING.md) for how to lint and test a change.
