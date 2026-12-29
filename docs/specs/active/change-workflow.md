---
id: change-workflow
status: active
date: 2026-12-25
scope:
  - .agents/skills/**
  - .claude/agents/**
  - packages/stream/pr_*.py
  - packages/stream/status.py
  - packages/stream/unfinished.py
  - packages/stream/worktrees.py
tags: [pull-request, review, skills, developer-experience]
---

# Ship small, reviewed changes

## Need

A developer working with agents often has several changes at once. Each one
needs to be quick to review, safe to merge and easy to revert. They can't drive
every step by hand.

## Requirements

- Asking for a change is enough to get a pull request for it. In a repository
  that says where its specs are, a substantial addition or change gets one for
  its spec first. That's unless the spec is already agreed, or you go without.
- You can ask for a number of the following, and get them in atomic pull
  requests:
  - small fixes
  - the changes most worth making
  - ways to get the same result for less
  - security fixes
- Of those, only the ones that are within the guardrails, accepted decisions and
  agreed specs, and need no decision from you first, are done. You're told which
  were passed over, and why.
- You can ask for a number of changes without saying what kind. You get those
  with the highest priority of all that checking finds, on the same terms.
- A pull request for a security fix picked in either way doesn't disclose a
  secret. Nor does it disclose a vulnerability that others could use in a
  repository they can read.
- Each step can be taken on its own, and what drives one step to the next can be
  left out.
- Where the steps are driven for you, the aim is a ready pull request, asking
  you only to decide what's substantial.
- Where they aren't, no step leads to another: you ask for each.
- Each pull request does one thing, on its own branch. Only tiny changes may
  share one, including those of a number you ask for.
- Work on one change doesn't disturb another, or the main checkout.
- Pushed history isn't rewritten.
- A pull request can be understood without the conversation that led to it.
- What was checked and what wasn't is reported, and nothing unchecked is
  reported as passing.
- A change is verified before it's pushed, with the checks that cover it, so
  that CI doesn't fail. When CI does fail, what let the fault through is fixed
  too.
- Each change is reviewed against the repository's own guide, unless you ask for
  no review. Whether the review must pass before merging is left to the owner's
  rules.
- A review counts only for the commits it covered.
- Findings are fixed, declined by you or left open, and none is lost.
- A re-review covers only what's new or still open.
- Rounds of fixes and re-reviews are limited, and then you're asked how to go
  on.
- You can see the work in flight, and what needs you.
- You can ask where a pull request is up to and have it carried on. An example
  is after you decline a finding or ask for an exemption.
- You can see every decision that's waiting to be made or accepted: the top five
  and how many more, or all if you ask.
- You can see what was started and not finished, in your checkout as well as on
  GitHub.
- A decision that needs a person is asked, not guessed.
- What merges is decided by the repository's owner.
- Nothing turns on auto-merge or merges for you. You do one or the other on each
  pull request.
- A pull request's approval, and then the explicit action to merge it, accept
  everything in it, exemptions and decisions included.
- No comment or review on a pull request accepts anything in it.
- Nothing said on a pull request is acted on until you confirm it, whoever said
  it. The findings of the agent's own reviews are the exception.
- Nothing is exempted, and no finding declined, unless you ask.
- A pull request lists each guardrail, spec and decision that it changes, so
  that whoever approves it can't miss them.
- A pull request that the owner's rules let through may merge, even while
  further changes to it are being made. Those merge later, so merging before
  them isn't a fault.

## Out of scope

- Running without a person or the owner's safeguards to decide what merges.
- Approving pull requests.
- Deploying or releasing what's merged.

## Success

You ask for a change and get a reviewed pull request without driving each step,
and are asked only for decisions that are yours. The pull request alone tells
you what changed and why, what was checked and what's still open.
