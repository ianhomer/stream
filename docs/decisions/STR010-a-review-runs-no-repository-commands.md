---
id: STR010
status: accepted
date: 2026-12-26
scope:
  - packages/stream/pr_git.py
  - packages/stream/pr_setup.py
  - packages/stream/programs.py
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
start a review unless every `clean`, `smudge` and `process` command in Git
config is one that `git lfs install` writes, or is empty. The Git commands of a
review also run without the relative entries of `PATH`, so that `git-lfs` isn't
found in the PR's worktree.

Git and Git LFS also run other programs that Git config or the environment
names, such as credential helpers, ssh, askpass programs and LFS extensions and
transfer agents. `pr_setup.py` doesn't start a review unless each is in a form
that [`programs.py`](../../packages/stream/programs.py) passes: a bare name or
an absolute path, with only arguments that can't name a file of the PR. For a
`!` credential helper or an ssh command, the shell can also expand `~/`. Git LFS
ignores these settings in a PR's `.lfsconfig`.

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
- A review doesn't start with any other filter, such as `git-crypt`'s, even a
  safe one. You then have to take it out of your Git config to review.
- A review also doesn't start with a helper or command that is safe but not in a
  form that passes, such as `!aws codecommit credential-helper $@`.
- Settings are read in the main checkout. One that an `includeIf` adds only in a
  review's worktree isn't checked.
- Programs that other config names, such as a `ProxyCommand` in `~/.ssh/config`,
  aren't checked.
- The review tooling itself runs from the installed clone, not the default
  branch on `origin`. If this repository's main checkout is on a PR's branch, a
  review runs that PR's unreviewed code.

## Rejected alternatives

- Refuse only values that look like a relative path: an argument, as in
  `!sh helper.sh`, names one too.
- Refuse only filter commands that name a relative path: programs take code from
  the folder they run in in too many ways to list each.
- Run the lint script of the default branch, as STR001 did: another repository's
  script can load the PR's code or config.
- Run only the syntax check that comes with these skills: it is safe, but CI
  already checks syntax, and a review is simpler if it runs no checks.
