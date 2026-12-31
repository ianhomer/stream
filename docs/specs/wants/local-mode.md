---
id: local-mode
status: want
date: 2026-12-27
scope:
  - .agents/skills/**
  - .claude/agents/**
  - install.py
  - packages/stream/**
tags: [local, git, branch, review, findings, install, state]
---

# Take a change from request to reviewed without GitHub

## Need

The change, review and findings skills all work through a pull request on
GitHub. A user can't use them in a Git repository that isn't on GitHub, or
before they're ready to share a branch.

A user who works on the skills needs to run the whole flow without GitHub, to
[evaluate](eval-stream.md) them.

Where a branch does have a pull request, its team may already have a review
process. A user may want findings fixed without conflicting with it, or adding
to what others read.

## Requirements

### The flow

- In local mode the user can take a change through the whole flow on a branch.
  That's making, describing and reviewing it, addressing the findings and
  reviewing it again.
- It works in any Git repository, including one with no remote.
- It needs no GitHub account, `gh` or network access to a Git host.
- Nothing is sent to GitHub or any other remote: no push, pull request, comment
  or status.
- A commit message says what changed, and doesn't mention the local review or
  its findings, as the user may share the branch themselves.
- A branch that also has a pull request can be reviewed locally, and the pull
  request is left as it is.
- Nothing merges the branch for the user. A person who merges it accepts
  everything in it.

### The record

- Each branch of each repository has one current Markdown file, stored locally.
  It holds all that a pull request would:
  - the description
  - the findings of each review, and the commits it covered
  - the comments, including the replies to findings
- A person can read that file and understand it on its own.
- Every step uses that file as the source of truth for what the change is for,
  what was found and what's still open.
- Making a new change always starts a new file, even if its branch name was used
  before. The old file is kept under a dated name, and nothing in it carries
  over.
- Every step that reads or writes the file first checks that it belongs to the
  branch's commits, and asks the user if it doesn't. So a branch the user made
  by hand doesn't pick up an old file.
- A follow-up to the same change keeps using its file.
- Only the agent writes in the file. The user reads it, and tells the agent what
  they think or decide. It records that where it matters, as coming from the
  user.
- The clear findings of a review that the agent started are fixed without
  asking, as they are on GitHub.
- The agent trusts everything in the file, as only it writes there.
- The file is cleared only when the user asks, even once the branch is merged or
  deleted.
- No finding is lost: each is fixed, needs no change, is declined by the user or
  is left open, across reviews and sessions.

### The state

- One machine can have several installs at once, each isolated from the others.
- Everything an install stores is in a state folder of its own, the files above,
  its configuration and the step log included. It writes to no other install's,
  and reads only the configuration in `user/primary/`, as below.
- Every state folder is under `~/.local/state/stream/`, so that nothing in it
  can be committed by mistake and it outlasts a worktree.
- The install the user works in is the default, and its state folder is
  `user/primary/`. Another install is given its own when it's made.
- One setting moves the whole of `~/.local/state/stream/`, such as to where a
  sandbox can write. It replaces those for worktrees and the step log.
- Worktrees and step logs from before this stay where they are.
- Within a state folder, a repository is known by its local path. Whatever is at
  the same path shares the same files, and a clone at another path has its own.
- Worktrees go in the state folder too, those of a review included. Two
  repositories of the same name don't share a folder for them.
- A worktree shares the files of the main checkout it belongs to.

### The configuration

- An install's choices, such as its mode and whether it's `stream` or `manual`,
  are in a configuration file in its state folder.
- A setting that isn't there comes from the configuration file in
  `user/primary/`. One that's in neither has a default.
- Installing again keeps the choices already made, unless the user gives new
  ones.

### The mode

- The user chooses the mode at install, for every repository. It's GitHub if
  they don't choose one.
- An install in GitHub mode can also work locally, change by change, as the user
  says:
  - "use local mode for this change" covers that change alone
  - "use local mode for now" covers each change the user goes on to ask for in
    that session, until they say otherwise
- A change keeps its mode through all its steps, in later sessions too, unless
  the user says otherwise. Choosing a mode for one change doesn't switch any
  other that's under way.
- An install in local mode never uses a GitHub connection, even if the user asks
  or one is there. Its scripts refuse to. Only its instructions stop the agent
  running `gh` or `git push` itself.
- It's clear which mode an install has, and which one a change is using.
- Working through GitHub stays as it is now.
- Local mode allows no exemptions. A finding that the change breaks a guide is
  fixed, or the guide is changed.
- A review is as safe, and judges a change by the same rules, in either mode.
- In local mode, a change is judged by the guides on the local default branch,
  even where there's an `origin`. That branch is `main`, unless the install's
  configuration names another for all its repositories. If a repository doesn't
  have it, the work stops and says so.
- A review in local mode says which commit's guides it judged by.
- The change, review and findings skills each still work on their own, as
  [G7](../../../GUARDRAILS.md#g7-the-change-review-and-findings-skills-stand-alone)
  requires.

## Out of scope

- Turning a local branch into a pull request on GitHub. The user can do that
  themselves, but no skill does it or allows for it.
- Syncing with a remote, such as fetching. The local default branch may be
  behind `origin`.
- Merging a branch automatically. A later version of this spec will look at it.
- How the skills are evaluated, which has a spec of its own.
- Sharing the file between machines or people.
- Protecting the file from other programs on the user's machine.
- Putting a GitHub connection out of the agent's reach, such as with a sandbox.
- Changing what a review checks.
- Configuration for a single repository.
- Git hosts other than GitHub, beyond using their repositories locally.

## Success

In a repository with no remote, the user asks for a change and gets a reviewed
branch. One file tells them what changed and why, what was found, what was done
about it and what's still open. Nothing has left the user's machine.

## Prerequisites

- [G1](../../../GUARDRAILS.md#g1-stay-within-the-intent) describes a flow
  through a pull request, and
  [G6](../../../GUARDRAILS.md#g6-a-review-runs-none-of-the-code-and-changes-none-of-it)
  lists what a review may do. Do they need changing first, to allow a branch
  with no pull request and writing the file?
- Agree that this changes choices we've made, when it's built. The reasons for
  them are beside the code:
  - The new worktree folder, and one setting for all state, go against
    [`worktrees.py`](../../../packages/stream/worktrees.py) and
    [`step_log.py`](../../../packages/stream/step_log.py).
- [Ship change](../active/ship-change.md) says asking for a change is enough to
  get a pull request, and where worktrees go. It needs changing to allow for
  local mode and the state folder.
- [Do work](../active/do-work.md) says the changes the user asks for by number
  come in pull requests. It needs changing to allow for local mode.
- [Track work](../active/track-work.md) speaks of pull requests and the git
  service provider, and says work is logged in one place. It needs changing to
  allow for local mode and a state folder for each install.
- [Trust the review](../active/review-trust.md) says a review judges by the
  guides as `origin` has them, and speaks of pull requests. It needs changing to
  allow for local mode.
- [Keep control](../active/keep-control.md) speaks of approving and merging a
  pull request, and of what it lists. It needs changing to allow for local mode.
- [Guidelines](../active/guidelines.md) speaks of pull requests for exemptions,
  decision records and reversals. It needs changing to allow for local mode.

## Work

- [ ] **W1 State folders:** each install stores everything in a folder of its
      own, worktrees and the step log included, and one setting moves them all.

- [ ] **W2 Configuration:** an install remembers its choices, the mode included.
      In local mode its scripts refuse to use GitHub.

- [ ] **W3 The record:** a script keeps each branch's Markdown file, and checks
      that it belongs to the branch's commits.

- [ ] **W4 Making a change:** `implement-change` works on a branch and its file,
      with nothing sent to a remote.

- [ ] **W5 Reviewing a change:** `review-pr` judges the branch by the guides on
      the local default branch, and puts its findings in the file.

- [ ] **W6 Addressing findings:** `address-findings` works from the file, and
      records what was done about each finding.

- [ ] **W7 The whole flow:** `stream` takes a change through these steps in
      local mode. An install in GitHub mode can do so for the changes the user
      says.
