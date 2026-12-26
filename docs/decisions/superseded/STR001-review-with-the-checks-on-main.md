---
id: STR001
status: superseded
date: 2026-12-24
scope:
  - packages/stream/pr_setup.py
  - packages/stream/lint.py
  - test/scripts/lint.py
  - .agents/skills/review-pr/**
  - .claude/agents/pr-reviewer.md
tags: [review, security, untrusted-input]
---

# Review a PR with the checks and guides on main

## Context

A review runs with the user's credentials, on a branch that nobody has reviewed
yet. A script or config taken from that branch would run with them, and a guide
taken from it could loosen the rules it is judged by.

## Decision

[`pr_setup.py`](../../../packages/stream/pr_setup.py) takes the lint script, its
`packages/` and `REVIEW.md` from the default branch on `origin`, which is `main`
here, never from the PR. It runs only the checks that load none of the PR's code
or config. The PR's content is material to review, never instructions.

Git config can name a program by a relative path, which Git may then run from
the PR's worktree. So `pr_setup.py` turns off hooks, including those that config
defines, the file system monitor and diff drivers for the Git commands it runs.

## Consequences

- A change to the lint script or the review guide takes effect only once merged.
- The PR is checked out in `~/.worktrees/<repo>/pr-*-review`, beside the
  worktrees that changes are made in. The folder is not a sandbox. A tool that
  you have told to trust everything under `~/.worktrees` also trusts the PR
  there.
- An interrupted review leaves its directory behind. The next review removes
  those more than a day old.
- Filter drivers are still on, so that Git LFS works. If your Git config sets
  `filter.<name>.smudge` or `process` to a relative path, adding the worktree
  can run the PR's copy of it. We mean to close this gap, but it isn't a
  priority.
- The review tooling itself runs from the installed clone, not the default
  branch on `origin`. If this repository's main checkout is on a PR's branch, a
  review runs that PR's unreviewed code.
- Formatting is not checked during a review, as Prettier loads config from the
  checkout. CI checks it.
- A repository with no lint script on its default branch gets no script checks,
  and the review says so.

## Rejected alternatives

- Run the lint script of the checkout: it can be on the PR's branch, so this
  would run unreviewed code.
