---
id: change-workflow
status: retired
date: 2026-12-25
scope:
  - .agents/skills/**
  - .claude/agents/**
  - packages/stream/pr_*.py
tags: [pull-request, review, skills, developer-experience]
---

# Ship small, reviewed changes

Replaced by:

- [ship change](../active/ship-change.md), for getting a change into a pull
  request
- [spec driven](../active/spec-driven.md), for agreeing a spec first
- [trust the review](../active/review-trust.md), for reviews and findings
- [keep control](../active/keep-control.md), for what merges and what needs your
  say
- [do the work worth doing](../active/do-work.md), for picking work
- [track work](../active/track-work.md), for seeing what's under way
- [share skills](../active/share-skills.md), for driving the steps or asking for
  each

## Need

A developer working with agents often has several changes at once. Each one
needs to be quick to review, safe to merge and easy to revert. They can't drive
every step by hand.

## Success

You ask for a change and get a reviewed pull request without driving each step,
and are asked only for decisions that are yours. The pull request alone tells
you what changed and why, what was checked and what's still open.
