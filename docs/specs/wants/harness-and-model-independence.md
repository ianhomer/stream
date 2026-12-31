---
id: harness-and-model-independence
status: want
date: 2026-12-26
scope:
  - .agents/skills/**
  - .claude/agents/**
  - install.py
  - packages/stream/install.py
  - packages/stream/worktrees.py
tags: [agents, harness, models, install, portability, worktrees, sandbox]
---

# Use any harness and any model

## Need

A user chooses their agent harness and models, and may change them. The skills
and their install assume Claude Code, and the reviewer agent names a model. So
another choice means changing this repository.

A harness can limit where an agent may write, such as with a sandbox. Skills
that name a folder of their own then fail. That can leave work half done, such
as a branch with no worktree.

[Share skills](../active/share-skills.md) and
[keep control](../active/keep-control.md) also ask things of a harness.

## Requirements

- The user can install and use the skills and agents with any harness. It needs
  only to run shell commands, read and edit files, and follow a skill's
  instructions.
- Claude Code comes first.
- The user can use them with any model, and choose which one does each job.
- The reviewer may have a default model, to keep its token use down, which the
  user can override.
- Changing harness or model needs no change to this repository.
- The safety rules hold whatever the harness and model.
- A harness with no subagents can still review, in the session, under the same
  safety rules.
- A harness can choose where the skills put worktrees, without knowing anything
  else about them.
- With no choice of folder made, the skills still work.
- The skills use the chosen folder at the first attempt.
- A folder that can't be used stops the work before anything is created, and
  says why. No other folder is used instead.

## Out of scope

- Harnesses that can't do what the first requirement names.
- Working the same, or as well, with every model.
- Choosing a harness or model for the user.
- Moving worktrees that already exist, and setting up a sandbox.

## Success

The user uses the skills with a harness and model of their choice, without
changing them. A harness is known to work once a change and its review have run
end to end in it. In a sandbox that allows the folder they chose, they get their
worktrees there, with no failed attempt and nothing left behind.

## Prerequisites

- Confirm that this spec is agreed, and that the work below is right.

## Work

- [ ] **W1 Installing:** the install works for any harness, with Claude Code
      first.

- [ ] **W2 Choosing models:** the user can choose the model for each job, the
      reviewer's included, without changing this repository.

- [ ] **W3 Reviewing without subagents:** a review can run in the session, under
      the same safety rules.

- [ ] **W4 Trying another harness:** a change and its review run end to end in
      one other than Claude Code, and what stops them is fixed.
