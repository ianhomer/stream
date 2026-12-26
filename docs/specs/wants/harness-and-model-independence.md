---
id: harness-and-model-independence
status: want
date: 2026-12-26
tags: [agents, harness, models, install, portability]
---

# Use any harness and any model

## Need

A developer chooses their own agent harness and models, and may change them. The
skills and their install assume Claude Code, and the reviewer agent names a
model, so another choice means changing this repository.

A harness also decides where an agent may write, such as with a sandbox. Skills
that name a folder of their own fail there, and can leave work half done, such
as a branch with no worktree.

## Requirements

- You can install and use the skills and agents with any harness.
- You can use them with any model, and choose which one does each job.
- Changing harness or model needs no change to this repository.
- The safety rules hold whatever the harness and model.
- A harness can choose where the skills put worktrees, without knowing anything
  else about them.
- With no choice made, the skills still work.
- The skills use the chosen folder at the first attempt.
- A folder that can't be used stops the work before anything is created, and
  says why. No other folder is used instead.

## Out of scope

- Working the same, or as well, with every model.
- Choosing a harness or model for you.

## Success

You use the skills with a harness and model of your choice, without changing
them. In a sandbox that allows only a folder you chose, a change and its review
get their worktrees there, with no failed attempt and nothing left behind.

# TODOs

- Does "any" mean any at all, or any that can do what the skills need, such as
  run shell commands? What is that minimum?
- Which harnesses come first, and how do we know one works?
- The review runs in a forked subagent with limited tools. What happens in a
  harness that has no subagents?
- Should the reviewer keep a default model, to keep its token use down?
- [G1](../../../GUARDRAILS.md#g1-stay-within-the-intent) aims not to tie you to
  one harness, and doesn't mention models. Does it need to change?
- Should this replace the harness lines in
  [reusable skills](../active/reusable-skills.md) and
  [safe agents](../active/safe-agents.md) when agreed?
