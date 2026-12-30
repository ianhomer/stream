---
id: change-workflow
status: active
date: 2026-12-25
scope:
  - .agents/skills/**
  - .claude/agents/**
  - packages/stream/pr_*.py
  - packages/stream/status.py
  - packages/stream/unfinished.py
tags: [pull-request, review, skills, developer-experience]
---

# Ship small, reviewed changes

## Need

A developer working with agents often has several changes at once. Each one
needs to be quick to review, safe to merge and easy to revert. They can't drive
every step by hand.

## Requirements

- You can ask for a number of the following, and get them in atomic pull
  requests:
  - small fixes
  - the changes most worth making
  - ways to get the same result for less
  - security fixes
- Of those, only the ones that are within the guardrails, accepted decisions and
  agreed specs, and need no decision from you first, are done. You're told which
  were passed over, and why.
- You can ask for a number of changes without saying what kind. You get those
  with the highest priority of all that checking finds, on the same terms.
- A pull request for a security fix picked in either way doesn't disclose a
  secret. Nor does it disclose a vulnerability that others could use in a
  repository they can read.
- Each step can be taken on its own, and what drives one step to the next can be
  left out.
- Where the steps are driven for you, the aim is a ready pull request, asking
  you only to decide what's substantial.
- Where they aren't, no step leads to another: you ask for each.
- You can see the work in flight, and what needs you.
- You can ask where a pull request is up to and have it carried on. An example
  is after you decline a finding or ask for an exemption.
- You can see every decision that's waiting to be made or accepted: the top five
  and how many more, or all if you ask.
- You can see what was started and not finished, in your checkout as well as on
  GitHub.

## Out of scope

None.

## Success

You ask for a change and get a reviewed pull request without driving each step,
and are asked only for decisions that are yours. The pull request alone tells
you what changed and why, what was checked and what's still open.
