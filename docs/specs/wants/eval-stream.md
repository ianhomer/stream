---
id: eval-stream
status: want
date: 2026-12-29
tags: [evals, skills, local, isolation, autonomy, quality]
---

# Measure how well the skills do

## Need

Someone who changes a skill, or the model that runs it, can't tell whether the
results got better or worse. A [test](test-stream.md) says whether the flow
works, not how good its changes, reviews and fixes are.

## Requirements

- A skill runs evals of stream in [local mode](local-mode.md), and measures how
  well each run did.
- It's a skill of its own, which works without the test skill installed.
- It meets what the [test spec](test-stream.md#requirements) requires of its
  skill, runs and clean up, with evals in place of tests. The state folder of a
  run is `evals/<uuid>/`.
- The results of evals can be compared, such as before and after a change to a
  skill.
- A result says what produced it: the version of the skills, the model and the
  configuration.

## Out of scope

- Evaluating the skills through GitHub.
- Choosing a model, or changing a skill, because of a result.

## Success

You run the same evals before and after changing a skill, and can tell whether
it got better or worse.

# TODOs

- What does an eval measure, and what judges it: a script, a model or you?
- Agents vary from run to run. How many runs make a result that can be relied
  on?
- Where are results kept, so that they outlast the clean up of their runs?
- This needs the same change to
  [G2](../../../GUARDRAILS.md#g2-a-person-or-the-owners-safeguards-decide-what-merges)
  as the [test spec](test-stream.md#todos).
