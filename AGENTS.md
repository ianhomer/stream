# AGENTS.md

## Project overview

Skills and agents for agentic development, which we use across repositories. See
the [README](README.md#install) for how to install them.

## Repository structure

```text
stream/
├── .agents/skills/    # Skills, one directory each with a SKILL.md
│   └── common/        # Scripts and pages that skills share, not a skill
├── .claude/
│   ├── agents/        # Subagent definitions
│   └── skills         # Link to ../.agents/skills
├── docs/              # Guides for people
│   ├── decisions/     # Why things are the way they are
│   └── specs/         # What we want and why
├── packages/          # Python modules behind the scripts, and their tests
├── test/              # Lint and test scripts, and the lint tools
├── GUARDRAILS.md      # Safety boundaries for every change
├── REVIEW.md          # Code review guide
├── install.py         # Links the skills and agents into ~/.claude
├── agent.py           # Makes git and gh act as a GitHub App
├── isolate.py         # Starts an agent in a sandbox, for those who opt in
├── TESTING.md         # How to test a change
├── VOICE.md           # Tone of voice
└── Makefile           # Setup, test and lint commands
```

## Guardrails

[GUARDRAILS.md](GUARDRAILS.md) sets out the safety boundaries for this
repository. Every change MUST meet them.

## Voice

Write in the voice that [VOICE.md](VOICE.md) sets out.

## Decisions and specs

Record design decisions in [docs/decisions](docs/decisions/README.md), and read
it before changing what a decision covers.

Specs of what we want and why are in [docs/specs](docs/specs/README.md). Write a
spec before building something new, and read the active and work in progress
ones that cover your change.

## Making changes

- Make each change on its own branch and open a pull request. Don't commit to
  `main`.
- If the main checkout is in use, work in a worktree. The installed skills link
  to the main checkout, so whatever it has checked out is what every session
  runs.
- Keep each change to what was asked.

## Testing

Read [TESTING.md](TESTING.md) before testing a change.

```bash
make test  # unit tests
make lint  # syntax, formatting and decision records
```

## Review

When reviewing a change, follow the guidance in [REVIEW.md](REVIEW.md).

## Conventions

- Scripts run on Python 3.11 and later, and work on macOS and Linux.
- Scripts may use a third-party library that adds value. Read
  [STR003](docs/decisions/STR003-write-scripts-in-python.md) before adding the
  first one.
- Logic goes in a module in `packages/stream/`, with unit tests in
  `packages/tests/`. A script anywhere else only calls it.
- A skill does one thing and runs no other skill. Only `stream` chains them. See
  [STR016](docs/decisions/STR016-only-the-stream-skill-chains-skills.md).
- A skill calls GitHub only through a script, never `gh` itself. See
  [STR009](docs/decisions/STR009-call-github-only-through-scripts.md).
- Pin dependencies as [GUARDRAILS.md](GUARDRAILS.md) says.
- Don't hardcode the paths, commands or names of one repository or machine in a
  skill.
- You MUST NOT regenerate or edit the tables in
  [Context sizes](docs/context-sizes.md) unless asked, even as part of a change
  or to fix a review finding. Out-of-date figures aren't a review finding.
