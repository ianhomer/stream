# AGENTS.md

## Project Overview

Skills and agents for agentic development, used across repositories. The
[README](README.md#install) describes how to install them.

## Repository Structure

```
stream/
├── .agents/skills/    # Skills, one directory each with a SKILL.md
├── .claude/
│   ├── agents/        # Subagent definitions
│   └── skills         # Link to ../.agents/skills
├── packages/          # Python modules behind the scripts, and their tests
├── test/              # Lint script and its node packages
├── GUARDRAILS.md      # Safety boundaries for every change
├── REVIEW.md          # Code review guide
├── install.py         # Links the skills and agents into ~/.claude
└── Makefile           # Setup and lint commands
```

## Guardrails

[GUARDRAILS.md](GUARDRAILS.md) defines the safety boundaries for this
repository. Every change MUST meet them.

## Making Changes

- Make each change on its own branch and open a pull request. Don't commit to
  `main`.
- Work in a worktree if the main checkout is in use. The installed skills link
  to it, so whatever it has checked out is what every session runs.
- Keep a change to what was asked.

## Testing

```bash
make setup     # once, to install Prettier
make test      # unit tests
make lint      # check everything
make lint-fix  # fix formatting
```

Nothing tests what the skills do, so say so when a change to one has not been
tried.

## Review

Review each pull request against [REVIEW.md](REVIEW.md) with the `review-pr`
skill.

## Conventions

- Scripts are Python 3.15 with only the standard library, and work on macOS and
  Linux.
- Logic goes in a module in `packages/stream/`, with unit tests in
  `packages/tests/`. A script anywhere else only calls it.
- Pin dependencies as [GUARDRAILS.md](GUARDRAILS.md) says.
- Don't hardcode the paths, commands or names of one repository or machine in a
  skill.
