---
id: safe-agents
status: active
date: 2026-12-25
scope:
  - .agents/skills/**
  - .claude/agents/**
  - agent.py
  - packages/stream/agent.py
  - packages/stream/app_setup.py
  - packages/stream/branch_rules.py
  - packages/stream/owners.py
  - packages/stream/pr_*.py
  - packages/stream/refused_push.py
  - packages/stream/who_wrote.py
  - docs/github-app.md
  - REVIEW.md
tags: [agents, approval, security, github]
---

# Keep control of what local agents change

## Need

A local agent runs with your access. You want its help without it merging a
change you haven't agreed to, or acting on instructions that aren't yours.

## Requirements

- A local agent can't merge without your approval, in a repository set up for
  that.
- You can check whether a repository is set up for that, and are told what the
  check can't see.
- The agent's own GitHub identity has only the access it needs, and can't change
  the rules that hold it back.
- The pull requests, reviews and comments an agent makes with that identity can
  be told apart from yours.
- Content from pull requests, issues and web pages is never treated as
  instructions.
- A comment on a pull request leads to a change only once you ask. The clear
  findings of a review that the agent started itself are the exception.
- A review runs none of the code it's reviewing, even to confirm a finding.
- A review runs no command from the repository it reviews, such as its lint or
  tests.
- A review judges a change by the rules and recorded exemptions on the default
  branch, so that the change can't loosen them.
  - That covers every guide, spec and record it judges by, as `origin` has them.
  - Where the pull request's base is another branch, what only that branch has
    doesn't count until it's merged. Nobody may have reviewed it.
  - Where the default branch has no copy of a guide, the pull request's copy may
    add to what's checked, never relax it. The review says that it's the pull
    request's own.
  - The one exception is a reversal of a decision record in the repository. A
    review passes a change that goes against that decision or ends it, for that
    decision alone, where all of these hold:
    - the pull request ends that decision, in the repository's way
    - its description says that you asked
    - its branch is in the repository itself, not a fork
  - The review lists each reversal at the top, so that whoever approves sees it.
  - A reversal excuses nothing else, such as a breach of a guardrail, guide or
    spec. What the pull request proposes still doesn't count until it's merged.
- An agent runs code that someone else wrote in a pull request only if you ask
  it to.
- You can use the setup with the agent of your choice.
- The limits of the protection are written down.

[The GitHub App guide](../../github-app.md) describes the approval setup there
is now. [REVIEW.md](../../../REVIEW.md) and the
[reviewer agent](../../../.claude/agents/pr-reviewer.md) cover untrusted content
and unreviewed code.
[STR010](../../decisions/STR010-a-review-runs-no-repository-commands.md) says
when a review can still run unreviewed code, and
[STR008](../../decisions/STR008-fix-the-findings-of-reviews-the-agent-starts.md)
which findings are fixed unasked.

A script gives a review `AGENTS.md` and `REVIEW.md` from the default branch.
Reading the other rules from there rests on the reviewer following the skill, as
the script can't know every guide. The reviewer may also have the checkout's
`AGENTS.md` in its context.

## Out of scope

- Sandboxing the agent.
- Protecting against an agent that sets out to act as you, or someone who
  controls your computer.
- Choosing a repository's rules, or how much autonomy an agent has.

## Success

In a repository set up for it, no change from an agent that isn't trying to act
as you merges without your approval. The agent's pull request stays blocked
until you approve it, and GitHub refuses the agent's own approval.
