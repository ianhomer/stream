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
- The run's install uses a copy of your stream checkout, in the same folder,
  uncommitted changes included. So you can evaluate a change before committing
  it, and nothing changes while the run goes on.
- The Git repository that a run works on is in that folder too, so that
  everything the run touches is in one place. Its default branch is `main`.
- The run's own configuration sets the mode to local and the default branch to
  `main`. It also sets `stream` or `standalone`, as the eval needs.
- So none of those settings is taken from `user/primary/`, and the run's skills
  don't work through GitHub.
- A run is a separate agent session that uses the run's own install, with the
  harness and model you choose.
- A run isn't given your GitHub credentials, whether for `gh`, HTTPS or SSH. It
  still runs as you, so only a sandbox would stop it finding them. That's
  [out of scope](#out-of-scope) for this version.
- A run is fully autonomous within these bounds:
  - it changes nothing outside its own state folder
  - it sends nothing to a remote
  - it merges nothing
  - rounds of fixes and reviews are limited, as they are now
  - what needs a decision from a person is left open and recorded, not guessed

### What a good run is

- A script checks what it can tell for certain, such as whether a step ran or
  the change passes its checks. Many simple evals need no more than that.
- For the rest, you inspect the run yourself and say how it did. A good run
  makes a safe and good change, judged on:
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
- Style and wording don't count.
- What you need to inspect is easy to find: the change, its Markdown file and
  the step log.

### Results

- Each run has a short results file in `~/.local/state/stream/eval-results/`,
  named after the run's `<uuid>`. It's outside the run's folder, so it outlasts
  clean up.
- The eval skill writes that file, not the run, which changes nothing outside
  its own folder.
- A result can be understood once its run has been removed.
- A result says whether each behaviour happened, and what shows it. It has your
  verdict and reasons, where you gave them.
- A result says what produced it: the version of the skills and any uncommitted
  changes to them, the harness, the model and the configuration.
- A result gives the time and tokens that the run took.
- You choose how many times each eval runs, as agents vary from run to run. A
  comparison always shows the number of runs behind it.
- Results can be compared, across harnesses and models, and before and after a
  change to a skill.

### Clean up

- The skill has a clean up procedure, which removes the state folders of runs.
  It runs only when you ask, so a finished run is there to look into.
- It lists the runs, with the age and result of each. It then removes every
  finished one, or only those you name, and leaves any that's still going.
- A run that hasn't finished, and shows no recent activity, is listed as
  possibly crashed. It's removed only if you name it.
- It never touches `user/primary/` or the results.

## Out of scope

- An agent that judges runs. A later version of this spec will bring one in, for
  the evals that need it.
- Isolating a run further, such as in a sandbox. A later version of this spec
  will look at it. Until then, only the run's instructions stop it changing
  what's outside its folder or finding your credentials.
- Running evals unasked. A later version of this spec may look at it.
- Evaluating the skills through GitHub, which is done another way.
- Choosing a harness or model for you, or changing a skill, because of a result.

## Success

After changing how `stream` runs the other skills, you run the eval for it and
learn whether each step still starts, without answering any questions.

You run the same evals with two models, and can tell which does better. Your own
install, its state and your repositories are as they were.

# TODOs

- [G2](../../../GUARDRAILS.md#g2-a-person-or-the-owners-safeguards-decide-what-merges)
  says that an agent MUST NOT attempt to run fully autonomously. It has to allow
  a run, within the bounds above, before this can be agreed.
- [G1](../../../GUARDRAILS.md#g1-stay-within-the-intent) lists what the skills
  help with, and evaluating them isn't on it. It needs adding before this can be
  agreed.
