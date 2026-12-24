# stream

Skills and agents for agentic development, which you can use in any of your
repositories. You are free to use them as they are, or cherry-pick any ideas.

## Install

Installing links the skills and the `pr-reviewer` agent into `~/.claude` (or
`$CLAUDE_CONFIG_DIR`), so you have them in every repository. From a clone of
this repository on `main`, not from a worktree, run:

```bash
./install.py
```

It's safe to run again, for example after a skill is added. It never replaces
anything that's already there, and tells you what it skipped.

You'll need Python 3.15, `git` and `gh` for the scripts.

Start a new Claude Code session to pick them up. From then on, a `git pull` in
the clone keeps them up to date.

## Approval

We recommend that a local agent acts as a GitHub App, so that merging needs your
approval. [Follow the GitHub App guide](docs/github-app.md), then run
`/check stream` from the agent's session to check the setup.

## Test and lint

Lint checks Python syntax and formatting, and needs Node.js and `pnpm`.

```bash
make setup     # once, to install Prettier
make test      # unit tests
make lint      # check everything
make lint-fix  # fix formatting
```

For faster feedback, add `changed` to cover only what your branch changes,
compared with `origin/main`: `make lint changed` or `make test changed`. If your
base is another branch, add `BASE=origin/<branch>`.
