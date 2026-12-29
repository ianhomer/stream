---
id: local-mode
status: want
date: 2026-12-27
tags: [local, git, branch, pull-request, review, findings]
---

# Take a change from request to reviewed without GitHub

## Need

The change, review and findings skills all work through a pull request on
GitHub. A developer can't use them in a Git repository that isn't on GitHub, or
before they're ready to share a branch.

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
  its findings, as the branch may be shared later.
- A branch that also has a pull request can be reviewed locally, and the pull
  request is left as it is.
- Nothing merges the branch for you.

### The record

- Each branch of each repository has one Markdown file, stored locally. It holds
  all that a pull request would:
  - the description
  - the findings of each review, and the commits it covered
  - the comments, including the replies to findings
- The files for every repository are kept under `~/.local/state/stream/`, so
  they can't be committed by mistake and outlast a worktree.
- A repository is known by its local path. Whatever is at the same path shares
  the same files, and a clone at another path has its own.
- A worktree shares the files of the main checkout it belongs to.
- A person can read that file and understand it on its own.
- Every step uses that file as the source of truth for what the change is for,
  what was found and what's still open.
- No finding is lost: each is fixed, needs no change, is declined by you or is
  left open, across reviews and sessions.

### The mode

- The mode is a setting of the local install, so you don't say which to use in
  each request.
- It's clear which mode is enabled.
- Working through GitHub stays as it is now.
- Local mode allows no exemptions. A finding that the change breaks a guide is
  fixed, or the guide is changed.
- A review is as safe, and judges a change by the same rules, in either mode.
- The change, review and findings skills each still work on their own, as
  [G7](../../../GUARDRAILS.md#g7-the-change-review-and-findings-skills-stand-alone)
  requires.

## Out of scope

- Sharing the file between machines or people.
- Changing what a review checks.
- Git hosts other than GitHub, beyond using their repositories locally.

## Success

In a repository with no remote, you ask for a change and get a reviewed branch.
One file tells you what changed and why, what was found, what was done about it
and what's still open. Nothing has left your machine.

# TODOs

- Can a local branch later become a pull request on GitHub? If so, does its
  description go with it, and do its findings stay local?
- Is the mode one setting for the whole install, or can each repository have its
  own? Someone may have some repositories on GitHub and others that aren't.
- Which mode applies where the setting was never chosen? GitHub would keep what
  happens now.
- Do you write comments in the file yourself, or only through the agent? If you
  do, an agent has to tell your words from its own.
- Is a finding fixed unasked from the file, when any local process could have
  added it?
- What accepts a change? On GitHub, approving and merging the pull request does.
- Which branch's rules judge the change where there's no `origin`? The local
  default branch would be the nearest to what happens now.
- Is the file removed once the branch is merged or deleted?
- [G1](../../../GUARDRAILS.md#g1-stay-within-the-intent) describes a flow
  through a pull request, and
  [G6](../../../GUARDRAILS.md#g6-a-review-runs-none-of-the-code-and-changes-none-of-it)
  lists what a review may do. Do they need changing first, to allow a branch
  with no pull request and writing the file?
