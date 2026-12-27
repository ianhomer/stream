---
id: STR029
status: accepted
date: 2026-12-27
scope:
  - .agents/skills/
  - install.py
  - packages/stream/
tags: [trust, owner, exemptions, approval, review, install]
supersedes: STR013
---

# PR approval is enough unless installed with comment-for-accept

## Context

[STR013](superseded/STR013-only-an-owners-approval-is-trusted.md) trusted only
an owner, which we keep. It also had the owner confirm an exemption, accepted
decision or declined guide breach with a comment or review on the pull request.
That was too much friction, as the owner approves the pull request anyway.

## Decision

An exemption, an accepted decision and a declined finding each need an owner of
each file concerned. An owner of a file is whoever `CODEOWNERS` on the default
branch names for it, or a repository admin where it names no one. Different
owners can each agree their part. What covers no file needs an owner of the
`CODEOWNERS` file. An agent doesn't make one for them.

An owner says so in their own agent session, or in a comment or review from
their account. On a pull request, their approval of it approves each exemption,
accepted decision or declined guide breach that its description records at the
time. One added or changed later needs a new approval, or an owner's comment or
review. Opening the pull request, or an agent's note, never makes or approves
one.

Confirming on the pull request is opt in, with
`install.py --comment-for-accept`, which is remembered until
`--no-comment-for-accept`. It is `comment_for_accept` in
`~/.config/stream-agent/config.toml`, as
[STR027](STR027-protect-workflows-only-when-asked.md) keeps its setting. With it
on, each counts only once an owner confirms it with a comment or review on the
pull request. It is the reviewer's install that counts. Otherwise a review may
pass one before the pull request is approved, without proof of who made it,
though whoever it names still has to be an owner. `pr-data.py` says which
applies, and takes settings it can't read as on.

What the skills do only with it on is in
[comment-for-accept.md](../../.agents/skills/common/comment-for-accept.md), in
the [common folder](STR022-share-through-a-common-folder.md). Their other pages
only point to it where `commentForAccept` is `true`, so that an agent with it
off never loads it.

On or off, a pull request's description lists each guardrail, spec and decision
record that it changes, so that whoever approves it can see what they approve.

A user doesn't need to be an owner to work on their own branch.

An accepted decision record on the default branch counts as it stands: merging
it is the proof, so nobody asks again who accepted it.

Whose comments an agent may act on without asking is a separate rule, about
trusting input rather than approving anything. In a run that the user started,
it is the account it is signed in as, and an owner of the file concerned. It
asks the user about anyone else's. A run that nobody started is narrower, as
[STR008](STR008-fix-the-findings-of-reviews-the-agent-starts.md) says.

## Consequences

- With confirmation off, a review takes a recorded exemption or accepted
  decision without proof of who made it. The approval is what settles it.
- Nothing checks whether an entry was added or changed after the approval.
- Where the repository requires no owner's approval, nobody may see it before it
  merges, and then it counts.
  [`/check stream`](../../.agents/skills/stream/healthcheck.md) gives a `TIP`
  where no code owner has to approve.
- The setting is per install, not per repository, so two people's reviews of one
  pull request can differ.
- `pr-data.py` marks what an owner wrote, so agents don't judge it.
- In a session, an agent asks GitHub who the owners are, but may have to take
  the user's word for who they are.
- If GitHub won't say who the owners are, such as a team the token can't read,
  nobody is treated as one.
- `CODEOWNERS` entries that are email addresses match no one.
- A collaborator who owns no files can't have findings fixed without the user
  agreeing.
- A review by `review-pr` that neither the signed in account nor an owner posted
  is ignored, so the next review covers the whole PR.

## Rejected alternatives

- Confirm on every install: too much friction.
- Drop confirmation: some may want the proof, where approval isn't required.
- A setting per repository: the user asked for it in the installation.
- GitHub's `OWNER` label: nobody in an organisation's repository has it.
- Repository admins alone: ignores who `CODEOWNERS` gives the files to.
