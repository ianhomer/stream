---
id: worktree-folder
status: active
date: 2026-12-26
tags: [agents, harness, worktrees, sandbox, portability]
---

# Let the harness choose where worktrees go

## Need

A harness decides where an agent may write, such as with a sandbox. Skills that
name a folder of their own fail there, and can leave work half done, such as a
branch with no worktree. This is one part of
[using any harness](../wants/harness-and-model-independence.md).

## Requirements

- A harness can choose where the skills put worktrees, without knowing anything
  else about them.
- With no choice made, the skills still work.
- The skills use the chosen folder at the first attempt.
- A folder that can't be used stops the work before anything is created, and
  says why. No other folder is used instead.

## Out of scope

- Moving worktrees that already exist.
- Setting up a sandbox.

## Success

In a sandbox that allows the folder you chose, a change and its review get their
worktrees there, with no failed attempt and nothing left behind.
