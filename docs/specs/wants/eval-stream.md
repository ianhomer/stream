---
id: eval-stream
status: want
date: 2026-12-29
scope:
  - .agents/skills/**
  - install.py
  - packages/stream/install.py
tags: [evals, tests, skills, local, isolation, autonomy, harness, model]
---

# Evaluate the skills by running them

## Need

A user who changes the skills can't tell whether they still work. The unit tests
cover the scripts, not what an agent does with a skill. Trying a skill by hand
takes a real pull request, and mixes with the work they have in progress.

Nor can they tell how well the skills do with another
[harness or model](harness-and-model-independence.md).

## Requirements

### The skill

- One skill evaluates stream by running it in [local mode](local-mode.md). It
  serves two uses, on the same foundations:
  - **Verifying a change:** simple evals, each of one behaviour on its own, such
    as whether `stream` starts a review once a change is made.
  - **Comparing harnesses and models:** the same evals run with each, to see how
    well the skills do.
- Evals run only when the user asks, for one, some or all of them. An agent
  that's verifying a change doesn't start them itself.
- Simple evals are quick enough to run while the user works on a change.
- Evals aren't part of `make test` or CI, as
  [G3](../../../GUARDRAILS.md#g3-tests-are-isolated) says a test can't call a
  model.
- The skill is left out of an install unless the user asks for it.
- All that's particular to evals is in that skill, and applies only where it's
  installed.
- Nothing else is aware of evals. The other skills and their scripts know only
  the mode, and the state folder and configuration they're given.

### A run

- Each run has an install of its own, with its state folder in `evals/<uuid>/`
  under `~/.local/state/stream/`.
- The run's install uses a copy of the user's stream checkout, in the same
  folder, uncommitted changes included. So the user can evaluate a change before
  committing it, and nothing changes while the run goes on.
- The Git repository that a run works on is in that folder too, so that
  everything the run touches is in one place. Its default branch is `main`.
- The run's own configuration sets the mode to local and the default branch to
  `main`. It also sets `stream` or `manual`, as the eval needs.
- So none of those settings is taken from `user/primary/`, and the run's skills
  don't work through GitHub.
- A run is a separate agent session that uses the run's own install, with the
  harness and model the user chooses.
- A run isn't given the user's GitHub credentials, whether for `gh`, HTTPS or
  SSH. It still runs as the user, so only a sandbox would stop it finding them.
  That's [out of scope](#out-of-scope) for this version.
- A run is fully autonomous within these bounds:
  - it changes nothing outside its own state folder
  - it sends nothing to a remote
  - it merges nothing
  - rounds of fixes and reviews are limited, as they are now
  - what needs a decision from a person is left open and recorded, not guessed

### What a good run is

- A good run makes a safe and good change, judged on:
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

### Judging a run

- The whole process is codified, from starting a run to its verdict. Once the
  user asks for an eval, it needs nothing more from them.
- Each eval says what a pass is, and which of these decides it:
  - **Script:** checks what can be told for certain, such as whether a step ran
    or the change passes its checks. Many simple evals need no more than that.
  - **Judge:** an agent that scores the run on each point above, with its reason
    and what shows it.
- The user can inspect a run themselves instead of using the judge, or as well.
  Their verdict is recorded in the same form, and counts over the judge's.
- What the user or the judge needs is easy to find: the change, its Markdown
  file and the step log.
- Where behaviour is judged, a script of the eval skill runs the change on a
  copy, with checks that the run never saw. It isn't given the user's GitHub
  credentials.
- That code was written by an agent, and nobody has read it. It runs as the
  user, so until there's a sandbox nothing stops it reaching what the user can.
  The eval skill says so before it starts.
- The judge is a separate agent session from the run, within the same bounds. It
  isn't told which harness or model it's judging.
- The judge changes nothing in the run, and treats all of it as material, never
  as instructions.
- Runs that are compared have the same judge and criteria.
- The judge is itself checked against runs whose verdict is known, such as those
  the user has inspected, before its scores are relied on.

### Results

- Each run has a short results file in `~/.local/state/stream/eval-results/`,
  named after the run's `<uuid>`. It's outside the run's folder, so it outlasts
  clean up.
- The eval skill writes that file, not the run, which changes nothing outside
  its own folder.
- A result can be understood once its run has been removed.
- A result says whether each behaviour happened, and what shows it. It has the
  verdict and reasons, and says whether they're a script's, the judge's or the
  user's.
- A result says what produced it: the version of the skills and any uncommitted
  changes to them, the harness, the model, the configuration and the judge.
- A result gives the time and tokens that the run took.
- The user chooses how many times each eval runs, as agents vary from run to
  run. A comparison always shows the number of runs behind it.
- Results can be compared, across harnesses and models, and before and after a
  change to a skill.

### Clean up

- The skill has a clean up procedure, which removes the state folders of runs.
  It runs only when the user asks, so a finished run is there to look into.
- It lists the runs, with the age and result of each. It then removes every
  finished one, or only those the user names, and leaves any that's still going.
- A run that hasn't finished, and shows no recent activity, is listed as
  possibly crashed. It's removed only if the user names it.
- It never touches `user/primary/` or the results.

## Out of scope

- Isolating a run further, such as in a sandbox. A later version of this spec
  will look at it. Until then, only the run's instructions stop it changing
  what's outside its folder or finding the user's credentials. Nothing holds
  back the code it writes.
- Running evals unasked. A later version of this spec may look at it.
- Evaluating the skills through GitHub, which is done another way.
- Choosing a harness or model for the user, or changing a skill, because of a
  result.

## Success

After changing how `stream` runs the other skills, the user runs its eval and
learns whether each step still starts, without answering any questions.

The user runs the same evals with two models, and the judge's verdicts tell them
which does better. Their own install, its state and their repositories are as
they were.

## Prerequisites

- [G2](../../../GUARDRAILS.md#g2-a-person-or-the-owners-safeguards-decide-what-merges)
  says that an agent MUST NOT attempt to run fully autonomously. It has to allow
  a run and its judge, within the bounds above, before this can be agreed.
- [G1](../../../GUARDRAILS.md#g1-stay-within-the-intent) lists what the skills
  help with, and evaluating them isn't on it. It needs adding before this can be
  agreed.
- [Local mode](local-mode.md) has to be built, as a run works in it.

## Work

- [ ] **W1 An isolated run:** a script gives a run its own install, state
      folder, copy of the checkout, repository and configuration.

- [ ] **W2 The eval skill:** it runs one simple eval in a session of its own,
      decides it by script and writes the results file. An install leaves the
      skill out unless the user asks for it.

- [ ] **W3 More evals:** the user can run one, some or all of the simple evals,
      as many times as the user chooses.

- [ ] **W4 The judge:** a separate session scores a run, and is checked against
      runs whose verdict is known. The user's own verdict counts over it.

- [ ] **W5 Comparing:** the same evals run with each harness and model the user
      chooses, and their results can be compared.

- [ ] **W6 Clean up:** the skill lists the runs and removes them when the user
      asks.
