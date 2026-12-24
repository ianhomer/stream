# stream

agentic development

## Install

Links the skills and the `pr-reviewer` agent into `~/.claude` (or
`$CLAUDE_CONFIG_DIR`), so they are available in every repository. Run from a
clone of this repository on `main`, not from a worktree:

```bash
./install.sh
```

It is safe to run again, such as after a skill is added. It never replaces
anything already there, and says what it skipped.

Start a new Claude Code session to pick them up. A `git pull` in the clone
updates them.

## Lint

Checks shell scripts and formatting. Needs `shellcheck`, Node.js and `pnpm`.

```bash
make setup     # once, to install Prettier
make lint      # check everything
make lint-fix  # fix formatting
```
