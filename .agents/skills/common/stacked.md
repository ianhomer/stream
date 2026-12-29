# Stacked PRs

A PR is stacked when its base is another PR's branch rather than the default
branch. These steps need only Git and `pr.py`, with no `gh` extension or
repository setting. Never rebase or force-push a branch in a stack.

In this page, `pr.py` is `python3 <skill-dir>/../common/pr.py`, where
`<skill-dir>` is the base directory of the skill you're running.

Before you merge, commit to or push another branch here, check who wrote it, as
[Code that someone else wrote](others-code.md) says.

## Before you work on a PR

`<base>` is `baseRefName` in `pr.py view <pr>`, and `<default>` is as
[Worktrees](worktrees.md) says.

If `<base>` isn't `<default>`, run `pr.py list --head <base> --state all`, and
leave out any from a fork. If the base's PR has merged, and none is open for
that branch:

1. Ask the user whether the branch is finished with, as a long-lived one, such
   as a release branch, merges through PRs too. If it is, point the PR at the
   branch that one merged into, its `baseRefName`, with
   `pr.py edit <pr> --base <new-base>`. If it isn't, leave the PR as it is.
2. In the PR's worktree, run `git fetch origin`, then
   `git merge origin/<new-base>`. After a squash merge this can conflict: keep
   what each side's changes were for, and ask if that isn't clear.
3. [Verify](verify.md) and `git push`.

If the base's PR was closed without merging, ask the user what to do.

If `<base>` is `<default>`, GitHub may have pointed a stacked PR there when it
deleted the merged branch. Run `pr.py list --base <default> --state merged`, and
leave out any from a fork. The PR still carries the commits of one if both of
these hold, so then do steps 2 and 3, with `<default>` as the new base:

- `git rev-list origin/<default>..HEAD` lists its `headRefOid`
- `git merge-base --is-ancestor <merge-commit> HEAD` fails, where
  `<merge-commit>` is the `oid` of its `mergeCommit`. Once this succeeds, the
  branch already has the merge.

## After you push to a branch with PRs on it

`pr.py list --base <branch>` lists the open PRs stacked on it. Leave out any
from a fork, as its branch isn't on `origin`. For each of the rest, in its
branch's [worktree](worktrees.md):

1. Run `git fetch origin`, then [pull the branch](#pulling-a-branch), then
   `git merge origin/<branch>`.
2. If a conflict's answer isn't clear, run `git merge --abort` and ask the user.
3. [Verify](verify.md) and `git push`.

Then do the same for the PRs stacked on that one. Tell the user which PRs you
updated, as each has new commits to review.

## Pulling a branch

A native GitHub stack rebases its branches, such as when its bottom PR merges.
Merging or pulling then would bring the old commits back. So before you pull or
merge a branch's remote, including after a rejected push, run
`git fetch origin`, then:

```bash
git merge-base --fork-point origin/<branch> HEAD
```

It prints the commit where your branch left the remote one, past or present.

- If `git merge-base --is-ancestor <that-commit> origin/<branch>` succeeds, the
  branch wasn't rewritten: run `git pull --no-rebase`.
- If that fails, it was rewritten. If the commit is `git rev-parse HEAD` and
  `git status --porcelain` prints nothing, run
  `git reset --keep origin/<branch>`. Otherwise leave the branch and ask the
  user.
- If `--fork-point` prints nothing, run `git pull --no-rebase` if either of
  `HEAD` and `origin/<branch>` is an ancestor of the other. Otherwise ask the
  user.
