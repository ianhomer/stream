---
id: STR029
status: accepted
date: 2026-12-27
scope:
  - .agents/skills/
  - install.py
  - packages/stream/
tags: [trust, owner, codeowners, exemptions, approval, review, install]
supersedes: STR013
---

# PR approval is enough unless installed with comment-for-accept

## Context

Owners had to accept changes with a comment on the pull request, as well as
approve it. That was too much friction.

## Decision

An owner only has to accept with a comment if the `comment-for-accept` flag is
on. Otherwise their approval of the pull request is enough.

This covers the exemptions, accepted decisions and declined guide breaches that
the description records when they approve. One added or changed later needs a
new approval, or an owner's comment.

Exemptions, accepted decisions and declined findings still need an owner. An
agent doesn't make one for them.

- The flag is off by default. Turn it on with `install.py --comment-for-accept`,
  and off with `--no-comment-for-accept`. The reviewer's install is the one that
  counts.
- On or off, the description lists each guardrail, spec and decision record that
  changes, so the approver can see them.
- Who counts as an owner is as in
  [STR013](superseded/STR013-only-an-owners-approval-is-trusted.md), which this
  supersedes, except for teams.
  [owners.md](../../.agents/skills/common/owners.md) has the rules.
- A team's members are only looked up if the `team-owners` flag is on. It's off
  by default. Turn it on with `install.py --team-owners`, and off with
  `--no-team-owners`.
- GitHub enforces code owner approval for teams itself. The lookup only serves
  what GitHub doesn't decide, such as a comment that declines a finding. It
  needs the app to have `Members: Read-only`.
- With the flag off, a team stands for nobody, and admins don't stand in for it.
- The extra rules for when `comment-for-accept` is on are only in
  [comment-for-accept.md](../../.agents/skills/common/comment-for-accept.md),
  read only then.

### Reading `CODEOWNERS`

[`owners.py`](../../packages/stream/owners.py) matches the patterns itself, as
GitHub documents them. A `**` that isn't a whole part of a path acts like `*`,
as in gitignore.

Where it can't be sure how GitHub reads a line, nobody counts as an owner of any
file. That covers:

- a `\`, `[` or `]` in a pattern, or a pattern that starts with `!`
- a `#` inside a word, `***`, `//`, or a pattern that is only `/`
- an owner that isn't a user, team, app or email address
- a character that can't be printed

GitHub says it skips a line with invalid syntax. We don't skip it, as a wrong
guess about which lines those are could give a file to another owner.

## Consequences

- With `comment-for-accept` off, a review may pass an exemption or decision
  before anyone has approved it. It checks that the person named is an owner,
  but not that they said it.
- Nothing checks whether an entry changed after the approval.
- Where no owner has to approve, it can merge unseen and then count.
  [`/check stream`](../../.agents/skills/stream/healthcheck.md) gives a `TIP`.
- Two reviewers can reach different results, as each has their own install.
- If the settings can't be read, `comment-for-accept` counts as on and
  `team-owners` as off, so that nobody more is trusted.
- With `team-owners` off, no comment or named exemption counts where only a team
  owns a file. `/check stream` gives a `SKIP` or `TIP` for such a line, as it
  can't check the team.
- If GitHub won't say who the owners are, nobody counts as one. Email addresses
  in `CODEOWNERS` match no one.
- One line that can't be read stops every answer until it is changed on the
  default branch. That includes a literal path such as `app/[id]/`, or
  `my\ dir/`.
- We keep the matcher in step with GitHub by hand. Tests cover its documented
  examples, and nothing checks against GitHub itself.
- In a session, an agent may have to take your word for who you are.
- `review-pr` ignores an earlier review unless the signed in account or an owner
  posted it, and reviews the whole PR again.

## Rejected alternatives

- Always ask for a comment: too much friction.
- Never ask: some want the proof, such as where approval isn't required.
- A setting per repository: it was asked for per installation.
- Trust GitHub's `OWNER` label: nobody has it in an organisation's repository.
- Trust only repository admins: that ignores `CODEOWNERS`.
- A `CODEOWNERS` library: it would be a new dependency in the approval path.
- `fnmatch`: its `*` also matches `/`.
- Skip a line that can't be read: the file could go to an earlier line's owner.
