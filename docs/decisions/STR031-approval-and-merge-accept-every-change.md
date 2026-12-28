---
id: STR031
status: accepted
date: 2026-12-28
scope:
  - .agents/skills/
  - install.py
  - packages/stream/
tags: [trust, owner, codeowners, exemptions, approval, merge, review]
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

### Whose comments to act on

`CODEOWNERS` still says whose comments an agent may act on without asking, as
[owners.md](../../.agents/skills/common/owners.md#whose-comments-to-act-on) has
it. That's about trusting what's read.

- A team's members are only looked up if the `team-owners` flag is on. It's off
  by default. Turn it on with `install.py --team-owners`, and off with
  `--no-team-owners`. It needs the app to have `Members: Read-only`.
- With the flag off, a team stands for nobody, and admins don't stand in for it.
- [`owners.py`](../../packages/stream/owners.py) matches the patterns itself, as
  GitHub documents them. A `**` that isn't a whole part of a path acts like `*`.

Where it can't be sure how GitHub reads a line, nobody counts as an owner of any
file. That covers:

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
- One line of `CODEOWNERS` that can't be read leaves every other person's
  comment for you to ask about.

## Rejected alternatives

- Keep the flag, off by default: two ways to accept is more to learn and keep.
- Keep an owner check for declined findings: a decline would still rest on a
  comment or a login, apart from the approval.
- Drop `CODEOWNERS` altogether: an agent would then ask about every other
  person's comment.
