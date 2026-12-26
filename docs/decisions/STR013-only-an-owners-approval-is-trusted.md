---
id: STR013
status: accepted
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
branch names for it, or a repository admin where it names no one. Different
owners can each agree their part.

An owner says so in their own agent session, or in a comment or review from
their account. An agent's note that an owner did counts only if it is posted
from an owner's account.

A user doesn't need to be an owner to work on their own branch.

## Consequences

- `pr-data.py` marks what an owner wrote, so agents don't judge it.
- Where the agent acts as a GitHub App, a review can't see what an owner said in
  a session. The owner has to comment on the PR too.
- In a session, an agent asks GitHub who the owners are, but may have to take
  the user's word for who they are.
- If GitHub won't say who the owners are, such as a team the token can't read,
  nobody is treated as one.
- `CODEOWNERS` entries that are email addresses match no one.
- A review by `review-pr` that neither the signed in account nor an owner posted
  is ignored, so the next review covers the whole PR.

## Rejected alternatives

- GitHub's `OWNER` label: nobody in an organisation's repository has it.
- Repository admins alone: ignores who `CODEOWNERS` gives the files to.
- Only an approving review counts: an owner couldn't settle a point in their own
  session.
