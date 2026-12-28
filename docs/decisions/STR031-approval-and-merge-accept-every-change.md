---
id: STR031
status: accepted
date: 2026-12-28
scope:
  - .agents/skills/
  - install.py
  - packages/stream/
tags: [trust, comments, codeowners, exemptions, approval, merge, review]
supersedes: STR029
---

# Approving and merging a pull request accepts every change in it

## Context

A comment could accept an exemption, a decision or a declined finding, where an
install asked for it. That needed a setting, its own rules and a check of who
owns each file.

## Decision

A pull request's approval, and then the explicit action to merge it, accept
everything in it. That includes guardrails, specs, decisions and exemptions.

- No comment or review accepts anything, and there's no setting that changes it.
- We don't check that whoever asks for an exemption or declines a finding owns
  the files. The user asks or declines, and an agent doesn't do either unasked.
- A review may pass what the description records before anyone approves it.
- The description lists each guardrail, spec and decision record that changes,
  and each exemption, so the approver can see them.
- A declined breach of a guide is recorded as an exemption, for the same reason.

### Acting on comments

No comment or review on a pull request is acted on until whoever runs the agent
confirms it in the session. Being an owner, the account the agent signs in as or
a bot makes no difference.
[owners.md](../../.agents/skills/common/owners.md#acting-on-comments) has it.

The findings of the agent's own `review-pr` reviews are still fixed without
asking, as [STR008](STR008-fix-the-findings-of-reviews-the-agent-starts.md) and
[STR021](STR021-continue-a-pr-from-its-own-reviews.md) say, so that rounds of
review don't stop to wait. A re-review builds only on a review posted from the
agent's account.

### Reading `CODEOWNERS`

`CODEOWNERS` is read only for `/check stream`, to tell whether a code owner's
approval covers every file.

- A team's members are only looked up if the `team-owners` flag is on. It's off
  by default. Turn it on with `install.py --team-owners`, and off with
  `--no-team-owners`. It needs the app to have `Members: Read-only`.
- [`owners.py`](../../packages/stream/owners.py) reads the file itself. Where it
  can't be sure how GitHub reads a line, the check says so. That covers:
  - a `\`, `[` or `]` in a pattern, or a pattern that starts with `!`
  - a `#` inside a word, `***`, `//`, or a pattern that is only `/`
  - an owner that isn't a user, team, app or email address
  - a character that can't be printed

## Consequences

- Who may accept a change is what the repository's rules on GitHub say. Where
  they need no approval, whoever merges accepts it.
- Nothing checks whether an entry changed after the approval.
- A `comment_for_accept` line left in your settings is ignored.
- `install.py` no longer takes `--comment-for-accept` or its `--no-` form.
- You're asked about your own comments too, and other people's wait while a run
  is unattended.

## Rejected alternatives

- Keep the flag, off by default: two ways to accept is more to learn and keep.
- Keep an owner check for declined findings: a decline would still rest on a
  comment or a login, apart from the approval.
- Act unasked on comments from owners, or from the account the agent signs in
  as: nothing shows that you've read them or want them acted on.
- Ask about the agent's own review findings too: every round would wait for you.
