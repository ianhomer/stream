# Inspect what the skills load

Run what the skills run, to see what goes into an agent's context.

A skill's context is made of:

- **Always:** the `name` and `description` of every installed skill and agent,
  and your repository's `AGENTS.md` or `CLAUDE.md`.
- **When a skill runs:** its `SKILL.md`, and for a forked skill its agent
  definition.
- **As steps need them:** the pages it links to, your repository's guides and
  the output of its scripts. A script's code isn't read, only what it prints.

## What each skill loads

The files are in `.agents/skills/`, and the agents in `.claude/agents/`.
`common/` pages are read only when a step reaches their link.

| Skill              | Its own files                                                                            | Shared pages in `common/`                                                                                                                                                                                                       | Your guides                                      |
| ------------------ | ---------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------ |
| `stream`           | `SKILL.md`, `review`, `ready`, `spec` for spec work, `picked` for "do N"                 | `acceptance`, `decisions`, `decision-records`, `remediation`, `spec-first`                                                                                                                                                      | Those of the skills it runs                      |
| `implement-change` | `SKILL.md`, `change-implementer`                                                         | `acceptance`, `commands`, `decisions`, `decision-records`, `decisions-in-a-change`, `exemptions`, `fixed-exemptions`, `logging`, `others-code`, `pr-description`, `pushing`, `remediation`, `spec-first`, `verify`, `worktrees` | `AGENTS.md`, `REVIEW.md`, `TESTING.md`           |
| `review-pr`        | `SKILL.md`, `pr-reviewer`, `re-review` for a re-review, `decision-records`, `exemptions` | `acceptance`, `commands`, `decisions`, `decision-records`, `exemptions`, `fixed-exemptions`, `pr-description`                                                                                                                   | `AGENTS.md`, `REVIEW.md` and the rules they name |
| `address-findings` | `SKILL.md`, `findings-fixer`, `decision-records`                                         | `acceptance`, `commands`, `decisions`, `decision-records`, `decisions-in-a-change`, `exemptions`, `fixed-exemptions`, `logging`, `others-code`, `pr-description`, `pushing`, `verify`, `worktrees`                              | `AGENTS.md`, `REVIEW.md`, `TESTING.md`           |
| `check`            | `SKILL.md`, one page for each ask, `decision-records`                                    | `acceptance`, `commands`, `decisions`, `decision-records`, `exemptions`, `remediation`, `spec-first`. For `stream`, `stream/healthcheck.md`, [the GitHub App guide](github-app.md)                                              | What the ask judges, such as guardrails or specs |
| `backfill-specs`   | `SKILL.md`, `format` with no specs to follow                                             | `decisions`, `decision-records`                                                                                                                                                                                                 | `AGENTS.md`, specs and their guide, guardrails   |

## Commands that only read

Run these from a checkout of the repository you're asking about. They use the
installed skills in `~/.claude/skills`, or `$CLAUDE_CONFIG_DIR/skills` if you
set it. Replace `12` with a PR number and `LOGIN` with a GitHub login.

```bash
# Pull requests
python3 ~/.claude/skills/common/pr.py default-branch
python3 ~/.claude/skills/common/pr.py view 12
python3 ~/.claude/skills/common/pr.py checks 12
python3 ~/.claude/skills/common/pr-data.py 12
python3 ~/.claude/skills/common/pr-data.py --new 12   # what a re-review reads

# Authors and the step log
python3 ~/.claude/skills/common/who-wrote.py 12       # open PRs only; may add to the step log
python3 ~/.claude/skills/common/steps.py show

# check
python3 ~/.claude/skills/check/status.py
python3 ~/.claude/skills/check/unfinished.py
python3 ~/.claude/skills/stream/installed.py
python3 ~/.claude/skills/stream/branch-rules.py
```

Some exit with a code other than 0 to report a result, such as `installed.py`
when something needs fixing. Each takes `--help`.

The skills also run Git commands that read, such as `git worktree list`,
`git ls-files`, `git grep` and `git show origin/main:REVIEW.md`.

## Commands that change something

> **Don't run these to inspect.** Read their `--help` instead, such as
> `python3 ~/.claude/skills/common/pr.py create --help`.

| Command                                        | What it changes                                      |
| ---------------------------------------------- | ---------------------------------------------------- |
| `pr.py create`, `edit`                         | Opens a PR, or edits one                             |
| `pr.py underway`, `result`, `review`           | Sets the `review` status, and posts a review         |
| `pr.py comment`, `reply`, `resolve`, `reopen`  | Comments and threads on a PR                         |
| `review-pr/pr-setup.py 12`                     | Fetches, and adds a temporary worktree               |
| `check/fetch-default.py`                       | Fetches the default branch                           |
| `common/worktrees.py`                          | May create the worktree folder                       |
| `common/steps.py log`                          | Adds to the step log                                 |
| `install.py`                                   | Links skills and agents into `~/.claude`             |
| `git fetch`, `pull`, `commit`, `merge`, `push` | Your checkout, or the remote                         |

`pr-setup.py` prints much of what a review reads. If you want to see it, run it,
then take away what it made with the directory that it printed:

```bash
python3 ~/.claude/skills/review-pr/pr-setup.py 12
python3 ~/.claude/skills/review-pr/pr-setup.py --remove DIRECTORY
```

## Measure it

`wc -c` counts bytes. For English text, four bytes are roughly a token, so use
it to compare, not to bill.

```bash
# Instructions, from a clone of this repository
wc -c .agents/skills/*/*.md .claude/agents/*.md

# A script's output
python3 ~/.claude/skills/common/pr-data.py 12 | wc -c

# Your guides
wc -c AGENTS.md REVIEW.md TESTING.md GUARDRAILS.md
```

For what a real session used, run `/context` in Claude Code.

[Context sizes](context-sizes.md) tracks what each case of a skill loads from
this repository.

## Suggest a cut

Look for:

- a long `description`, as every session pays for it
- the same rule said in a skill and in a page it links to
- a page read in full for one paragraph of it
- a section of a `SKILL.md` that few runs reach, which could be a page of its
  own
- script output with fields that no step uses, or that repeats the diff or the
  PR description
- a guide of yours that's read by more than one forked agent in one change

Then ask for the change, giving the file or command and its size. A smaller
skill that skips a safety step costs more than it saves, so keep what the
[guardrails](../GUARDRAILS.md) rely on.
