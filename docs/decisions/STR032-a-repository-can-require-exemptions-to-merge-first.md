---
id: STR032
status: accepted
date: 2027-01-01
scope:
  - .agents/skills/
  - install.py
  - packages/stream/
tags:
  - trust
  - comments
  - codeowners
  - exemptions
  - approval
  - merge
  - auto-merge
  - autonomy
  - review
supersedes: STR031
---

# Only the user merges, and approving and merging a pull request accepts every change in it

## Context

Accepting by comment needed a setting, and auto-merge could merge a PR that
nobody had seen. STR031 settled both, and let a review pass an exemption that
only the description records. A review can't tell whether the user really asked
for one, so some repositories want each merged first.

## Decision

A pull request's approval, and then the explicit action to merge it, accept
everything in it. That includes guardrails, specs, decisions and exemptions.

- No comment or review accepts anything, and there's no setting that changes it.
- We don't check that whoever asks for an exemption or declines a finding owns
  the files. The user asks or declines, and an agent doesn't do either unasked.
- A review may pass what the description records before anyone approves it.
- A repository's guardrails may require an exemption from them to be on the
  default branch before a change that needs it can pass. A review reads that
  from the default branch. This repository's guardrails do.
- The description lists each guardrail, spec and decision record that changes,
  and each exemption, so the approver can see them.
- A declined breach of a guide is recorded as an exemption, for the same reason.

### Merging is left to the user

Every PR is opened with auto-merge off. The user turns it on, or merges, on each
one. No skill or script does either, even when asked.

- Auto-merge is otherwise not this repository's concern. No script turns it off
  or reports whether it's on, and the healthcheck doesn't ask for a repository
  to allow it.
- Skills never approve a PR or bypass the owner's checks, as
  [G2](../../GUARDRAILS.md#g2-a-person-or-the-owners-safeguards-decide-what-merges)
  says. `stream` sets a `review` status, which an owner can require.

### Acting on comments

No comment or review on a pull request is acted on until whoever runs the agent
confirms it in the session. Being an owner, the account the agent signs in as or
a bot makes no difference.
[acceptance.md](../../.agents/skills/common/acceptance.md#acting-on-comments)
has it.

The findings of the agent's own `review-pr` reviews are still fixed without
asking, as [STR008](STR008-fix-the-findings-of-reviews-the-agent-starts.md)
says, so that rounds of review don't stop to wait. It also says which reviews
those are where the agent's identity is shared with the user. A re-review builds
only on a review posted from the agent's account.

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

- Where guardrails require that, an exemption for a single change takes a pull
  request of its own, merged first.
- Nothing merges until a person has acted on that PR. Each PR needs a click,
  even where the repository's rules would hold it back anyway.
- Once the user turns auto-merge on, a PR may merge before its review, or a
  follow-up, unless the rules hold it back. Stopping that is for the user.
- What's needed from the user may say to merge a PR that they've already set to
  auto-merge.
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

- Require every repository to merge exemptions first: a one-off would take two
  pull requests where nobody asked for that.
- Turn auto-merge on where the user asks: an open PR would still need a command
  for it, unless they asked before it was opened. Turning it on by hand is
  safer, and adds little friction.
- Turn it on where the repository's rules require an approval and the `review`
  status: an agent's change would still merge without a step for that PR.
- Turn it off, report it and recommend that it's allowed: each is code and
  instruction to maintain for a choice that's the user's.
- Keep the flag, off by default: two ways to accept is more to learn and keep.
- Keep the `team-owners` setting, and ask for `Members: Read-only`: a setting
  and a permission to keep, for one line of a check.
- Keep an owner check for declined findings: a decline would still rest on a
  comment or a login, apart from the approval.
- Act unasked on comments from owners, or from the account the agent signs in
  as: nothing shows that you've read them or want them acted on.
- Ask about the agent's own review findings too: every round would wait for you.
