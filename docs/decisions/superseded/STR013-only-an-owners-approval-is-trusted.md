---
id: STR013
status: superseded
date: 2026-12-26
scope:
  - .agents/skills/
  - packages/stream/owners.py
  - packages/stream/pr_data.py
tags: [trust, owner, exemptions, review]
---

# Only an owner's approval is trusted

## Context

A user, or anyone GitHub labels a member or collaborator, could decline a
finding or make an exemption. Neither means they have a say over the files.
GitHub only labels someone `OWNER` on a repository under their own account.

## Decision

An exemption, an accepted decision and a declined finding each need an owner of
each file concerned. An owner of a file is whoever `CODEOWNERS` on the default
branch names for it, or a repository admin where it names no one.

Different owners can each agree their part. What covers no file needs an owner
of the `CODEOWNERS` file.

An owner says so in their own agent session, or in a comment or review from
their account.

On a pull request, an exemption, accepted decision or declined guide breach
needs more. It counts only once an owner confirms it there with a comment or
review.

Opening the pull request, or an agent's note, isn't enough. An agent may open it
from the owner's account, and others can edit its description.

A user doesn't need to be an owner to work on their own branch.

An accepted decision record on the default branch counts as it stands: merging
it is the proof, so nobody asks again who accepted it. One that isn't merged yet
needs the confirmation above.

Whose comments an agent may act on without asking is a separate rule, about
trusting input rather than approving anything. In a run that the user started,
it is the account it is signed in as, and an owner of the file concerned. It
asks the user about anyone else's.

A run that nobody started is narrower, as
[STR008](../STR008-fix-the-findings-of-reviews-the-agent-starts.md) says.

## Consequences

- `pr-data.py` marks what an owner wrote, so agents don't judge it.
- An owner who settles a point in a session still has to comment on or review
  the pull request for it to count there.
- In a session, an agent asks GitHub who the owners are, but may have to take
  the user's word for who they are.
- If GitHub won't say who the owners are, such as a team the token can't read,
  nobody is treated as one.
- `CODEOWNERS` entries that are email addresses match no one.
- What merges is up to the repository's checks. Where they need no owner's
  approval, a record that no owner saw can merge, and then it counts.
  [`/check stream`](../../../.agents/skills/stream/healthcheck.md) gives a `TIP`
  where no code owner has to approve.
- A collaborator who owns no files can't have findings fixed without the user
  agreeing.
- A review by `review-pr` that neither the signed in account nor an owner posted
  is ignored, so the next review covers the whole PR.

## Rejected alternatives

- GitHub's `OWNER` label: nobody in an organisation's repository has it.
- Repository admins alone: ignores who `CODEOWNERS` gives the files to.
- Only an approving review counts: an owner couldn't settle a point in their own
  session.
