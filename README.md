# stream

agentic development

## Install

Links the skills and the `pr-reviewer` agent into `~/.claude` (or
`$CLAUDE_CONFIG_DIR`), so they are available in every repository. Run from a
clone of this repository on `main`, not from a worktree:

```bash
./install.py
```

It is safe to run again, such as after a skill is added. It never replaces
anything already there, and says what it skipped.

The scripts need Python 3.15, `git` and `gh`.

Start a new Claude Code session to pick them up. A `git pull` in the clone
updates them.

## Approval

So that only you can approve changes, and no local agent can,
[run the agent as a GitHub App](docs/github-app.md).

## Test and lint

Lint checks Python syntax and formatting. It needs Node.js and `pnpm`.

```bash
make setup     # once, to install Prettier
make test      # unit tests
make lint      # check everything
make lint-fix  # fix formatting
```

Add `changed` to cover only what your branch changes, compared with
`origin/main`, as in `make lint changed` or `make test changed`. For another
base branch, add `BASE=origin/<branch>`.
