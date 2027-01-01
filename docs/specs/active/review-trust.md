---
id: review-trust
status: active
date: 2026-12-30
scope:
  - .agents/skills/**
  - .claude/agents/**
  - packages/stream/pr_*.py
  - packages/stream/status.py
  - REVIEW.md
tags: [review, findings, security, agents]
---

# Trust the review

## Need

A user relies on a review to find what's wrong with a change, often before
reading it. The review needs to assure alignment and guideline compliance. The
review needs to do this without running any of the code from the change.

## Requirements

- Where the steps of a change are driven for the user, each change is reviewed,
  unless the user asks for no review. A review is against the repository's own
  guide. Whether the review must pass before merging is left to the owner's
  rules.
- A review counts only for the commits it covered.
- Findings are fixed, declined by the user or left open, and none is lost.
- A re-review covers only what's new or still open.
- Rounds of fixes and re-reviews are limited. After the limit is reached the
  user is asked how to proceed.
- A review runs none of the code it's reviewing, even to confirm a finding.
- A review runs no command from the repository it reviews, such as its lint or
  tests.
- A review judges a change by the guides, specs, decisions and exemptions on the
  default branch, as `origin` has them, so that the change can't loosen them.
  - Where the pull request's base is another branch, what only that branch has
    doesn't count until it's merged. Nobody may have reviewed it.
  - Where the default branch has no copy of a guide, the pull request's copy may
    add to what's checked, never relax it. The review says that it's the pull
    request's own.
- So that work keeps flowing, the user can ask for a change to set a rule aside,
  by ending a decision (a reversal) or recording an exemption. A review accepts
  that before it's merged where all of these hold:
  - the pull request records it, a reversal by ending the decision in the
    repository's way
  - its description says that the user asked
  - its branch is in the repository itself, not a fork
  - it sets aside only what it names
- An exemption also has to meet the review's
  [rules for exemptions](../../../.agents/skills/review-pr/exemptions.md), such
  as saying how it will end.
- The review lists each reversal and exemption at the top, so that whoever
  approves sees it.
- A long standing or wide ranging exemption from a guardrail must be on the
  default branch first, as [guidelines](guidelines.md#exemptions) says.
- A review's worktree is temporary. One left behind is removed by a later review
  once it's more than a day old.

[REVIEW.md](../../../REVIEW.md) and the
[reviewer agent](../../../.claude/agents/pr-reviewer.md) cover untrusted content
and unreviewed code.
[STR010](../../decisions/STR010-a-review-runs-no-repository-commands.md) says
when a review can still run unreviewed code.

A script gives a review `AGENTS.md` and `REVIEW.md` from the default branch.
Reading the other rules from there rests on the reviewer following the skill, as
the script can't know every guide. The reviewer may also have the checkout's
`AGENTS.md` in its context.

## Out of scope

- Deciding what merges, and approving pull requests.
- Choosing what a repository's guides ask of a change.
- Sandboxing the reviewer.

## Success

A review tells the user which commits it covered and what's still open. Apart
from a reversal or exemption that the user asked for and can see, nothing that
the change proposes loosened how it was judged. None of its code ran.
