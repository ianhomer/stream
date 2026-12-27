# Comment for accept

Read this only where `commentForAccept` in what [pr-data.py](pr-data.py) prints
is `true`: the install asks an owner to confirm on the PR, as
`install.py --comment-for-accept` does. It is the reviewer's install that
counts, so when you review, `commentForAccept` reflects yours.

It changes what [Owners](owners.md) says in the ways below. The rest of that
page still applies.

## On a pull request

An owner's approval of the PR isn't enough to approve an exemption, an accepted
decision or a declined guide breach.

- Each counts only where the owner makes or agrees it in their own words, in a
  comment or review from their account. Run the check with the authors of those
  that say it.
- Naming an owner isn't enough, even from an owner's account, and nor is a
  comment starting `**Declined by an owner:**`.
- A review doesn't pass what the description records until it counts this way.

## In your session

An owner can't decline a guide breach there. They have to confirm it on the PR,
as above.
