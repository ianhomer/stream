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
[acceptance.md](../../.agents/skills/common/acceptance.md#acting-on-comments)
has it.

The findings of the agent's own `review-pr` reviews are still fixed without
asking, as [STR008](STR008-fix-the-findings-of-reviews-the-agent-starts.md) and
[STR021](STR021-continue-a-pr-from-its-own-reviews.md) say, so that rounds of
review don't stop to wait. A re-review builds only on a review posted from the
agent's account.

### Reading `CODEOWNERS`

`CODEOWNERS` is read only for `/check stream`, to tell whether a code owner's
approval covers every file.

- A team's members are looked up with whatever access `gh` already has, to find
  a team with nobody in it. The app is asked for no permission for this. Where a
  team can't be listed, the check says so.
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
- `comment_for_accept` and `team_owners` lines left in your settings are
  ignored.
- `install.py` no longer takes `--comment-for-accept`, `--team-owners` or their
  `--no-` forms.
- An app without `Members: Read-only` may not be able to list a team, so the
  check reports that it didn't check it.
- You're asked about your own comments too, and other people's wait while a run
  is unattended.

## Rejected alternatives

- Keep the flag, off by default: two ways to accept is more to learn and keep.
- Keep the `team-owners` setting, and ask for `Members: Read-only`: a setting
  and a permission to keep, for one line of a check.
- Keep an owner check for declined findings: a decline would still rest on a
  comment or a login, apart from the approval.
- Act unasked on comments from owners, or from the account the agent signs in
  as: nothing shows that you've read them or want them acted on.
- Ask about the agent's own review findings too: every round would wait for you.
