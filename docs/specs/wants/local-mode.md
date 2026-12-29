---
id: local-mode
status: want
date: 2026-12-27
tags: [local, git, branch, review, findings, install, evals]
---

# Take a change from request to reviewed without GitHub

## Need

The change, review and findings skills all work through a pull request on
GitHub. A developer can't use them in a Git repository that isn't on GitHub, or
before they're ready to share a branch.

Someone who works on the skills needs to run the whole flow in evals and in
local testing. Through GitHub, each run needs a real repository, an account and
a network, and leaves a pull request behind.

Where a branch does have a pull request, its team may already have a review
process. A developer may want findings fixed without conflicting with it, or
adding to what others read.

## Requirements

### The flow

- In local mode you can take a change through the whole flow on a branch: make
  it, describe it, review it, address the findings and review it again.
- It works in any Git repository, including one with no remote.
- It needs no GitHub account, `gh` or network access to a Git host.
- Nothing is sent to GitHub or any other remote: no push, pull request, comment
  or status.
- A commit message says what changed, and doesn't mention the local review or
  its findings, as you may share the branch yourself.
- A branch that also has a pull request can be reviewed locally, and the pull
  request is left as it is.
- Nothing merges the branch for you. Merging it yourself accepts everything in
  it.

### The record

- Each branch of each repository has one Markdown file, stored locally. It holds
  all that a pull request would:
  - the description
  - the findings of each review, and the commits it covered
  - the comments, including the replies to findings
- A person can read that file and understand it on its own.
- Every step uses that file as the source of truth for what the change is for,
  what was found and what's still open.
- You and the agent can both write comments in the file. The agent checks with
  you before acting on one that's unclear or may not be yours.
- The clear findings of a review that the agent started are fixed without
  asking, as they are on GitHub.
- The file is cleared only when you ask, even once the branch is merged or
  deleted.
- No finding is lost: each is fixed, needs no change, is declined by you or is
  left open, across reviews and sessions.

### The state

- One machine can have several installs at once, each isolated from the others.
- Everything an install stores is in a state folder of its own, the files above,
  its configuration and the step log included. It writes to no other install's,
  and reads only the configuration in `user/primary/`, as below.
- Every state folder is under `~/.local/state/stream/`, so that nothing in it
  can be committed by mistake and it outlasts a worktree:

  | Folder          | For                                       |
  | --------------- | ----------------------------------------- |
  | `user/primary/` | The install you work in, which is default |
  | `tests/<uuid>/` | One test of the skills                    |
  | `evals/<uuid>/` | One eval run                              |

- One setting moves the whole of `~/.local/state/stream/`, such as to where a
  sandbox can write. It replaces those for worktrees and the step log.
- Worktrees and step logs from before this stay where they are.
- Within a state folder, a repository is known by its local path. Whatever is at
  the same path shares the same files, and a clone at another path has its own.
- Worktrees go in the state folder too, those of a review included. Two
  repositories of the same name don't share a folder for them.
- A worktree shares the files of the main checkout it belongs to.

### Tests and evals

- One skill tests stream and another runs its evals. Each gives a run an install
  and a state folder of its own.
- All that's particular to tests and evals is in those two skills, and applies
  only where they're installed.
- Nothing else is aware of tests or evals. The other skills and their scripts
  know only the mode, and the state folder and configuration they're given.
- The Git repository that a run works on is in the run's state folder too, so
  that everything the run touches is in one place. Its default branch is `main`.
- A run uses local mode only, as its purpose is to test the skills, not GitHub.
- A run is a separate agent session that uses the run's own install.
- A run is fully autonomous within these bounds:
  - it changes nothing outside its own state folder
  - it sends nothing to a remote
  - it merges nothing
  - rounds of fixes and reviews are limited, as they are now
  - what needs a decision from a person is left open and recorded, not guessed
- Each has a clean up procedure, which removes the state folders of its own
  runs. It runs only when you ask, so a finished run is there to look into.
- Clean up lists the runs, with the age and result of each. It then removes
  every finished one, or only those you name, and leaves any that's still going.
- A run that hasn't finished, and shows no recent activity, is listed as
  possibly crashed. It's removed only if you name it.
- Clean up never touches `user/primary/`.

### The configuration

- An install's choices, such as its mode and whether it's `stream` or
  `standalone`, are in a configuration file in its state folder.
- A setting that isn't there comes from the configuration file in
  `user/primary/`. One that's in neither has a default.
- The test and eval skills always set the mode to local, and the default branch
  to `main`, in a run's own file. So neither is taken from `user/primary/`.
- Installing again keeps the choices already made, unless you give new ones.

### The mode

- You choose the mode at install. An install works either through GitHub or
  locally, for every repository, and no request or repository changes that.
- The mode is GitHub if you don't choose one.
- It's clear which mode is enabled.
- Working through GitHub stays as it is now.
- Local mode allows no exemptions. A finding that the change breaks a guide is
  fixed, or the guide is changed.
- A review is as safe, and judges a change by the same rules, in either mode.
- In local mode, a change is judged by the guides on the local default branch,
  even where there's an `origin`. That branch is `main`, unless the install's
  configuration names another for all its repositories. If a repository doesn't
  have it, the work stops and says so.
- The change, review and findings skills each still work on their own, as
  [G7](../../../GUARDRAILS.md#g7-the-change-review-and-findings-skills-stand-alone)
  requires.

## Out of scope

- Turning a local branch into a pull request on GitHub. You can do that
  yourself, but no skill does it or allows for it.
- Syncing with a remote, such as fetching. The local default branch may be
  behind `origin`.
- Merging a branch automatically. A later version of this spec will look at it.
- Testing the skills through GitHub, which is done another way.
- What the test and eval skills check, and how they judge a run.
- Sharing the file between machines or people.
- Changing what a review checks.
- Configuration for a single repository.
- Git hosts other than GitHub, beyond using their repositories locally.

## Success

In a repository with no remote, you ask for a change and get a reviewed branch.
One file tells you what changed and why, what was found, what was done about it
and what's still open. Nothing has left your machine.

An eval installs the skills in local mode with a state of its own, runs the same
flow on a repository in that state, and judges the result from the branch and
the file. Your own install and its state are as they were.

# TODOs

- Are the test and eval skills left out of an install unless you ask for them?
- [G1](../../../GUARDRAILS.md#g1-stay-within-the-intent) describes a flow
  through a pull request, and
  [G6](../../../GUARDRAILS.md#g6-a-review-runs-none-of-the-code-and-changes-none-of-it)
  lists what a review may do. Do they need changing first, to allow a branch
  with no pull request and writing the file?
- [G2](../../../GUARDRAILS.md#g2-a-person-or-the-owners-safeguards-decide-what-merges)
  says that an agent MUST NOT attempt to run fully autonomously. It has to allow
  a test or eval run, within the bounds above, before this can be agreed.
- Remembering `stream` or `standalone` goes against
  [STR019](../../decisions/STR019-install-in-stream-or-standalone-mode.md), and
  the new worktree folder and setting against
  [STR014](../../decisions/STR014-the-harness-names-the-worktree-folder.md) and
  [STR015](../../decisions/STR015-log-the-skills-steps-as-json-lines.md). New
  records need to replace them when this is built.
