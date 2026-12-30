---
id: ship-a-change
status: active
date: 2026-12-30
scope:
  - .agents/skills/**
  - .claude/agents/**
  - packages/stream/pr_actions.py
  - packages/stream/pr_setup.py
  - packages/stream/worktrees.py
tags: [pull-request, worktrees, verification, developer-experience]
---

# Ship a change

## Need

A developer asks agents for changes, often several at once, while other work is
under way. Each request needs to become a small pull request that's been
verified, without disturbing that work.

## Requirements

- Asking for a change is enough to get a pull request for it. In a repository
  that says where its specs are, a substantial addition or change gets one for
  its spec first. That's unless the spec is already agreed, or you go without.
- Each pull request does one thing, on its own branch. Only tiny changes may
  share one, including those of a number you ask for.
- Work on one change doesn't disturb another, or the main checkout.
- Pushed history isn't rewritten.
- A pull request can be understood without the conversation that led to it.
- What was checked and what wasn't is reported, and nothing unchecked is
  reported as passing.
- A change is verified before it's pushed, with the checks that cover it, so
  that CI doesn't fail. When CI does fail, what let the fault through is fixed
  too.
- Changes and reviews are made in worktrees, in `~/.worktrees/<repo>/` unless
  you choose otherwise.
- You can choose another folder with `STREAM_WORKTREES_DIR`. A relative path, or
  a folder that can't be written to, stops any work that needs a new worktree,
  and you're told why. No other folder is used instead.
- When you start a change, the worktrees of changes whose pull requests are
  merged or closed are removed. Removal is never forced, so one with uncommitted
  work is left, and you're told.
- A review's worktree is temporary. One left behind is removed by a later review
  once it's more than a day old.
- Making or reviewing a change never switches the main checkout's branch, or
  edits or commits a file there. The only changes made there bring the default
  branch up to date and install a missing tool inside it.

## Out of scope

- Deploying or releasing what's merged.

## Success

You ask for a change and get a small pull request that makes sense on its own
and says what was verified. Your other work carries on undisturbed.
