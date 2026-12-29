# Stacked PRs

A PR is stacked when its base is another PR's branch rather than the default
branch. These steps need only Git and `pr.py`, with no `gh` extension or
repository setting. Never rebase or force-push a branch in a stack.

In this page, `pr.py` is `python3 <skill-dir>/../common/pr.py`, where
`<skill-dir>` is the base directory of the skill you're running.

Before you merge, commit to or push another branch here, check who wrote it, as
[Code that someone else wrote](others-code.md) says.

## Before you work on a stacked PR

`<base>` is `baseRefName` in `pr.py view <pr>`. Run
`pr.py list --head <base> --state all`, and leave out any from a fork. If the
base's PR has merged, and none is open for that branch:

1. Point the PR at the branch that one merged into, its `baseRefName`, with
   `pr.py edit <pr> --base <new-base>`. GitHub only does this itself when it
   deletes the merged branch.
2. In the PR's worktree, run `git fetch origin`, then
   `git merge origin/<new-base>`. After a squash merge this can conflict: keep
   what each side's changes were for, and ask if that isn't clear.
3. [Verify](verify.md) and `git push`.

If the base's PR was closed without merging, ask the user what to do.

## After you push to a branch with PRs on it

`pr.py list --base <branch>` lists the open PRs stacked on it. For each, in its
branch's [worktree](worktrees.md):

1. Run `git fetch origin`, then `git pull --no-rebase`, then
   `git merge origin/<branch>`.
2. If a conflict's answer isn't clear, run `git merge --abort` and ask the user.
3. [Verify](verify.md) and `git push`.

Then do the same for the PRs stacked on that one. Tell the user which PRs you
updated, as each has new commits to review.

## When a branch was rewritten on GitHub

A native GitHub stack rebases its branches, such as when its bottom PR merges.
Merging or pulling then would bring the old commits back. After
`git fetch origin`, and before any pull or merge of the remote branch, the
branch was rewritten if both of these hold:

- `git merge-base --is-ancestor HEAD origin/<branch>` fails, and so does the
  same with the two the other way round
- `git log -g --format=%H origin/<branch>` lists `git rev-parse HEAD`, so all
  you have locally was once on the remote

Then, if `git status --porcelain` prints nothing, run
`git reset --keep origin/<branch>`. If it prints something, or the fetch said
`forced update` and `HEAD` isn't listed, leave the branch and ask the user.
