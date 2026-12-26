---
id: cherry-pick-parts
status: want
date: 2026-12-26
tags: [skills, agents, install, portability]
---

# Take only the parts you want

## Need

A developer who wants one skill, and not the rest, can't tell what else it
needs. The skills use each other and the Python modules behind their scripts, so
a part copied on its own can have broken links and scripts that don't run.

## Requirements

- You can use a part without taking all of them.
- What each part depends on is documented.

## Out of scope

- Publishing each part as a package of its own.

## Success

You take one part, with what its documentation lists, and it works.

# TODOs

- What is a part: a skill, an agent, a script such as `agent.py`, or a group of
  them?
- How do you take a part: copy it, link it, or name it to `install.py`?
- Where are the dependencies documented, and what keeps that true as they
  change?
- Do the [reusable skills](../active/reusable-skills.md) requirements already
  cover some of this, and should this spec replace that line when agreed?
- Is publishing each part on its own really out of scope?
