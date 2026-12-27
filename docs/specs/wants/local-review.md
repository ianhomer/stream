---
id: local-review
status: want
date: 2026-12-27
tags: [review, findings, pull-request, local]
---

# Review a pull request without posting the findings on it

## Need

Sharing a review's findings on the pull request suits many changes. Where the
repository or team already has a review process, a developer may also want a
choice: to have the pull request reviewed, and its findings fixed, without them
conflicting with that process or adding to what others have to read. Keeping
findings local is an alternative to sharing them, not a replacement.

## Requirements

- A local review doesn't conflict with other review processes on the pull
  request, or give others more to read.
- A review has two modes: one shares its findings on the pull request, and one
  keeps them local.
- The mode is a setting of the local install, so reviews there use one mode or
  the other, without being told in each request.
- It is clear which mode is enabled.
- Local findings are recorded in a Markdown file, one for each pull request of
  each repository.
- A person can read that file and understand it on its own.
- In local mode, fixing findings and reviewing again use that file as the source
  of truth for what was found and what is still open.
- No finding is lost: each is fixed, needs no change, is declined by an owner or
  is left open, across reviews and sessions.
- Nothing from a local review, neither a finding nor a reply to one, is sent to
  GitHub.
- Local mode allows no exemptions: a finding that the change breaks one of the
  repository's guides is fixed, or the setting is changed to shared mode and the
  pull request reviewed again.
- Sharing on the pull request works as it does now.
- The review and findings skills each still work on their own, as
  [G7](../../../GUARDRAILS.md#g7-the-change-review-and-findings-skills-stand-alone)
  requires.

## Out of scope

- Reviewing changes that have no pull request.
- Sharing local findings between machines or people.
- Changing what a review checks.

## Success

With local mode enabled, you ask for a review, then for its findings to be
fixed, then for another review. Each step knows what the last one found and did,
and the pull request shows no finding or reply.

# TODOs

- Which mode applies where the setting was never chosen? Sharing would keep what
  happens now.
- Where is the file kept? Outside the repository, such as beside the step log in
  `~/.local/state/stream`, it can't be committed by mistake and outlasts a
  worktree.
- Does a local review still set the `review` status? It shows on GitHub that a
  review happened and whether findings are open. Without it, a repository that
  requires it can't merge, and one that requires nothing can merge with findings
  open.
- Should a pull request opened for local review have auto-merge off?
- How does an owner decline a finding that isn't a guide breach? The file can be
  written by the agent, so it can't show that an owner said something.
- Are findings that others post on the pull request brought into the file, or
  handled there as now?
- Is a finding fixed unasked from the file, when any local process could have
  added it?
- Is the file removed once the pull request merges or closes?
- [G6](../../../GUARDRAILS.md#g6-a-review-runs-none-of-the-code-and-changes-none-of-it)
  lists what a review may do. Does writing the file need adding there?
