# stream

Skills and agents for agentic development, which you can use in any of your
repositories. Each change is made on its own branch and pull request, then
reviewed against the repository's own review guide, and the findings are
addressed before it merges. The `/check` skill reports whether a repository
meets its guardrails, has testing set up well and has the GitHub settings these
skills need. `/check alignment` looks deeper, and reports where the guardrails,
specs, decisions and implementation disagree. `/check what next` recommends the
five changes most worth making. `/check status` shows the open PRs, their
reviews and findings, and what is needed from you.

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

## Options

You can configure a local agent to act as a GitHub App, so that merging needs
your approval. [Follow the GitHub App guide](docs/github-app.md), then run
`/check stream` from the agent's session to check the setup.

## Testing

See [TESTING.md](TESTING.md) for how to lint and test a change.
