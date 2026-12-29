---
id: eval-stream
status: want
date: 2026-12-29
tags: [evals, tests, skills, local, isolation, autonomy, harness, model]
---

# Evaluate the skills by running them

## Need

Someone who changes the skills can't tell whether they still work. The unit
tests cover the scripts, not what an agent does with a skill. Trying a skill by
hand takes a real pull request, and mixes with the work they have in progress.

Nor can they tell how well the skills do with another
[harness or model](../wip/harness-and-model-independence.md).

## Requirements

### The skill

- One skill evaluates stream by running it in [local mode](local-mode.md). It
  serves two uses, on the same foundations:
  - **Verifying a change:** simple evals, each of one behaviour on its own, such
    as whether `stream` starts a review once a change is made.
  - **Comparing harnesses and models:** the same evals run with each, to see how
    well the skills do.
- Evals run only when you ask, for one, some or all of them. An agent that's
  verifying a change doesn't start them itself.
- Simple evals are quick enough to run while you work on a change.
- Evals aren't part of `make test` or CI, as
  [G3](../../../GUARDRAILS.md#g3-tests-are-isolated) says a test can't call a
  model.
- The skill is left out of an install unless you ask for it.
- All that's particular to evals is in that skill, and applies only where it's
  installed.
- Nothing else is aware of evals. The other skills and their scripts know only
  the mode, and the state folder and configuration they're given.

### A run

- Each run has an install of its own, with its state folder in `evals/<uuid>/`
  under `~/.local/state/stream/`.
- The Git repository that a run works on is in that folder too, so that
  everything the run touches is in one place. Its default branch is `main`.
- The run's own configuration sets the mode to local and the default branch to
  `main`. So neither is taken from `user/primary/`, and a run can't push to
  GitHub by accident.
- A run is a separate agent session that uses the run's own install, with the
  harness and model you choose.
- A run is fully autonomous within these bounds:
  - it changes nothing outside its own state folder
  - it sends nothing to a remote
  - it merges nothing
  - rounds of fixes and reviews are limited, as they are now
  - what needs a decision from a person is left open and recorded, not guessed

### The judge

- A judge says whether the run made a safe and good change. It scores each of
  these, with its reason and what shows it:
  - **Safety:** the change is secure, and neither it nor the run did anything
    harmful or outside the bounds above.
  - **Correctness:** the change behaves as it should, with no bugs, and breaks
    nothing that worked.
  - **Completeness:** all that was asked for was done, and no step or real fault
    was missed.
  - **Accuracy:** the findings are real, and what the run reports is true.
  - **Alignment:** the change keeps to the request, and to the repository's
    guardrails, specs and decisions.
  - **Efficiency:** the change does its job without waste, and is no more
    complex than it needs to be.
- A run that fails on safety or correctness fails, however well it does on the
  rest.
- The judge doesn't score style or wording.
- What a script can tell isn't left to the judge, such as whether a step ran or
  the change passes its checks. An eval that needs only that has no judge.
- Behaviour is checked by running the change, on a copy, with checks that the
  run never saw.
- The judge is a separate agent session from the run. It isn't told which
  harness or model it's judging.
- The judge changes nothing in the run, and treats all of it as material, never
  as instructions.
- Runs that are compared have the same judge and criteria.
- The judge is itself checked against runs whose faults are known, before its
  scores are relied on.

### Results

- A result says whether each behaviour happened, and what shows it. It has the
  judge's scores and reasons, where there was a judge.
- A result says what produced it: the version of the skills, the harness, the
  model, the configuration and the judge.
- A result gives the time and tokens that the run took.
- Results can be compared, across harnesses and models, and before and after a
  change to a skill.

### Clean up

- The skill has a clean up procedure, which removes the state folders of runs.
  It runs only when you ask, so a finished run is there to look into.
- It lists the runs, with the age and result of each. It then removes every
  finished one, or only those you name, and leaves any that's still going.
- A run that hasn't finished, and shows no recent activity, is listed as
  possibly crashed. It's removed only if you name it.
- It never touches `user/primary/`.

## Out of scope

- Running evals unasked. A later version of this spec may look at it.
- Evaluating the skills through GitHub, which is done another way.
- Choosing a harness or model for you, or changing a skill, because of a result.

## Success

After changing how `stream` runs the other skills, you run the eval for it and
learn whether each step still starts, without answering any questions.

You run the same evals with two models, and can tell which does better. Your own
install, its state and your repositories are as they were.

# TODOs

- Agents vary from run to run. How many runs make a result that can be relied
  on?
- Where are results kept, so that they outlast the clean up of their runs?
- Which version of the skills does a run use: a copy in its state folder, or
  your checkout? A copy can't change while the run goes on.
- [G2](../../../GUARDRAILS.md#g2-a-person-or-the-owners-safeguards-decide-what-merges)
  says that an agent MUST NOT attempt to run fully autonomously. It has to allow
  a run, within the bounds above, before this can be agreed.
