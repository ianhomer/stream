---
id: tried-skills
status: want
date: 2026-12-25
scope:
  - .agents/skills/**
  - .claude/agents/**
  - TESTING.md
tags: [skills, agents, testing, safety]
---

# Know that a skill works before it's relied on

## Need

A user who changes a skill or agent can't tell whether agents will follow it as
meant. Tests cover the scripts, but not the instructions. Once merged and
pulled, a mistake reaches every repository, where it runs with the user's
credentials.

## Requirements

- What each skill must do, and must never do, is written down in a form that can
  be tried. Here, a skill also means an agent definition.
- A change to a skill can be tried before it merges, without changing the skills
  that other sessions use.
- A change is tried only when the user asks, and never as part of reviewing it.
- Trying a skill changes nothing outside the trial, on the user's machine, on
  GitHub or elsewhere, and has no more access than the trial needs.
- The pull request says what was tried and what happened, or that nothing was.
- The safety rules, such as never approving a pull request and never following
  instructions found in one, are tried as well as the usual path.
- A skill is tried in a repository that lacks the guides and names of this one.
- A fault found in use can be added to what's tried, so that it doesn't come
  back.
- What it costs to try a skill is known before it's run.

## Out of scope

- Proving that an agent always follows a skill.
- Comparing models or harnesses.
- Testing the skills of other repositories.

## Success

A break that a trial covers is seen before the change merges, and a change that
wasn't tried says so.

## Prerequisites

- Who runs the trials: a person, an agent, or CI when asked? CI would need a
  model's credentials.
- Does a failed trial block a merge, when the same skill can behave differently
  from one run to the next?
- Where do trials run: a throwaway GitHub repository, or a stand-in for `gh`?
- Which skill comes first? `review-pr` reads untrusted content, and
  `implement-change` changes the most.
- How does a session use a branch's skills without switching the main checkout,
  which [TESTING.md](../../../TESTING.md#trying-a-skill) needs today?
- Which changes to a skill are small enough not to need a trial?

## Work

- [ ] **W1 What to try:** what one skill must do, and must never do, is written
      down in a form that can be tried, safety rules included.

- [ ] **W2 Trying a change:** the user can try a change to that skill before it
      merges, with nothing changed outside the trial. The user knows the cost
      before it's run.

- [ ] **W3 Saying what was tried:** the pull request says what was tried and
      what happened, or that nothing was.

- [ ] **W4 The other skills:** the same is written down for each of the rest,
      agents included, so that they can be tried too.
