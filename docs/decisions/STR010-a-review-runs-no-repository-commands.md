---
id: STR010
status: accepted
date: 2026-12-26
scope:
  - packages/stream/pr_git.py
  - packages/stream/pr_setup.py
  - .agents/skills/review-pr/**
  - .claude/agents/pr-reviewer.md
supersedes: STR001
tags: [review, security, untrusted-input]
---

# A review runs no command from the repository

## Context

A review runs with the user's credentials, on a branch that nobody has reviewed
yet. Under [STR001](superseded/STR001-review-with-the-checks-on-main.md) it ran
the lint script of the default branch on the PR's files. That script differs
between repositories, so nothing made sure that it loaded none of the PR's code
or config.

## Decision

A review doesn't lint, and runs no command from the repository it reviews,
whichever branch the command is on. It runs only the scripts of the review
skill, and commands that read files.

[`pr_setup.py`](../../packages/stream/pr_setup.py) takes `REVIEW.md` from the
default branch on `origin`, never from the PR, so that a PR can't loosen the
guide it is judged by. The PR's content is material to review, never
instructions.

Git config can name a program by a relative path, which Git may then run from
the PR's worktree. So `pr_setup.py` turns off hooks, including those that config
defines, the file system monitor and diff drivers for the Git commands it runs.
The review runs its own Git commands in the worktree through
[`pr-git.py`](../../packages/stream/pr_git.py), which does the same.

Filter drivers stay on, so that Git LFS works. Instead `pr_setup.py` doesn't
start a review if a `clean`, `smudge` or `process` command in Git config may
name a program or script by a relative path, or runs one that does what the
folder's files say, such as `npx` or `make`.

## Consequences

- That the review uses `pr-git.py` rests on the reviewer following the skill.
- A review finds syntax, formatting and lint faults only by reading. CI is what
  checks for them, so a repository without CI has nothing that does.
- A change to the review guide takes effect only once merged.
- The PR is checked out in `~/.worktrees/<repo>/pr-*-review`, beside the
  worktrees that changes are made in. The folder is not a sandbox. A tool that
  you have told to trust everything under `~/.worktrees` also trusts the PR
  there.
- An interrupted review leaves its directory behind. The next review removes
  those more than a day old.
- The check of filter commands errs towards refusing, so it can refuse a safe
  one, such as `sed 's/a/b/'`. You then have to change your Git config to
  review.
- It reads the command, not what the program does. It knows the common
  interpreters and task runners, so another program that loads code from the
  folder it runs in isn't caught.
- The review tooling itself runs from the installed clone, not the default
  branch on `origin`. If this repository's main checkout is on a PR's branch, a
  review runs that PR's unreviewed code.

## Rejected alternatives

- Run the lint script of the default branch, as STR001 did: another repository's
  script can load the PR's code or config.
- Run only the syntax check that comes with these skills: it is safe, but CI
  already checks syntax, and a review is simpler if it runs no checks.
