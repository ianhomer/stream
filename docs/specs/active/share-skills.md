---
id: share-skills
status: active
date: 2026-12-25
scope:
  - .agents/skills/**
  - .claude/agents/**
  - agent.py
  - install.py
  - packages/stream/**
  - test/requirements.txt
  - README.md
  - docs/github-app.md
tags: [skills, agents, install, portability]
---

# Share skills across repositories

## Need

A developer who works across repositories copies ways of working from one to the
next, and the copies drift apart. Some want the steps of a change driven for
them, and others want to ask for each.

## Requirements

- One copy of each skill and agent serves every repository.
- A skill doesn't assume the paths, commands or names of one repository or
  machine.
- What differs between repositories comes from their own guides, and a missing
  guide doesn't stop the work.
- Installing is one command, which is safe to run again and replaces nothing.
- You choose at install whether the steps of a change are driven for you, which
  is the default, or each is asked for.
- Each step can be taken on its own, and what drives one step to the next can be
  left out.
- Where the steps are driven for you, the aim is a ready pull request, asking
  you only to decide what's substantial.
- Where they aren't, no step leads to another: you ask for each.
- In manual mode, a review isn't posted to the pull request and sets no status.
- An improvement to an installed skill or agent reaches every repository without
  installing it again. Installing again adds new ones.
- They work on macOS and Linux, and what your machine needs first is listed.
- You can cherry-pick a part, with what it depends on.
- They avoid tying you to one agent harness, where they can. So setting up the
  agent's identity starts no agent: you start your own.
- Dependencies are few and pinned.

## Out of scope

- Instructions that apply to one repository only, which belong there.

## Success

You can use the skills in a repository that has never seen them, without
changing them. Where you chose to have the steps of a change driven, you get a
ready pull request without driving each one. Otherwise each step waits for you
to ask.
