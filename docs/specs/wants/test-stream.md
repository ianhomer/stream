---
id: test-stream
status: want
date: 2026-12-29
tags: [tests, skills, local, isolation, autonomy]
---

# Test the skills by running them

## Need

Someone who changes the skills can't tell whether they still work. The unit
tests cover the scripts, not what an agent does with a skill. Trying a skill by
hand takes a real pull request, and mixes with the work they have in progress.

## Requirements

### The skill

- A skill tests stream by running the flow in [local mode](local-mode.md).
- It's left out of an install unless you ask for it.
- All that's particular to testing is in that skill, and applies only where it's
  installed.
- Nothing else is aware of tests. The other skills and their scripts know only
  the mode, and the state folder and configuration they're given.
- A test runs only when you ask, never as part of `make test` or CI.

### A run

- Each run has an install of its own, with its state folder in `tests/<uuid>/`
  under `~/.local/state/stream/`.
- The Git repository that a run works on is in that folder too, so that
  everything the run touches is in one place. Its default branch is `main`.
- The run's own configuration sets the mode to local and the default branch to
  `main`. So neither is taken from `user/primary/`, and a run can't push to
  GitHub by accident.
- A run is a separate agent session that uses the run's own install.
- A run is fully autonomous within these bounds:
  - it changes nothing outside its own state folder
  - it sends nothing to a remote
  - it merges nothing
  - rounds of fixes and reviews are limited, as they are now
  - what needs a decision from a person is left open and recorded, not guessed

### Clean up

- The skill has a clean up procedure, which removes the state folders of its own
  runs. It runs only when you ask, so a finished run is there to look into.
- It lists the runs, with the age and result of each. It then removes every
  finished one, or only those you name, and leaves any that's still going.
- A run that hasn't finished, and shows no recent activity, is listed as
  possibly crashed. It's removed only if you name it.
- It never touches `user/primary/`, or the runs of another skill.

## Out of scope

- Testing the skills through GitHub, which is done another way.
- Measuring how well the skills do, which [evals](eval-stream.md) cover.

## Success

After changing a skill, you ask for a test and learn whether the flow still
works, without answering any questions. Your own install, its state and your
repositories are as they were.

# TODOs

- What does a test check, and what makes it pass or fail?
- Which version of the skills does a run use: a copy in its state folder, or
  your checkout? A copy can't change while the run goes on.
- [G2](../../../GUARDRAILS.md#g2-a-person-or-the-owners-safeguards-decide-what-merges)
  says that an agent MUST NOT attempt to run fully autonomously. It has to allow
  a run, within the bounds above, before this can be agreed.
