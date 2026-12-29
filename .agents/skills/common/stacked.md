# Stacked PRs

A PR is stacked when its base is another PR's branch rather than the default
branch. GitHub can link such PRs into a stack, which this page works with
through [stack.py](stack.py). It runs GitHub's `gh-stack` extension. Never run
the extension yourself.

In this page, `stack.py` is `python3 <skill-dir>/../common/stack.py`, where
`<skill-dir>` is the base directory of the skill you're running.

`stack.py rebase` and `stack.py push` are the only ways to rewrite pushed
history: for the branches of a GitHub stack, never the default branch, and with
`--force-with-lease`. Don't rebase or force-push any other way.

Before you merge, rebase, commit to or push another branch here, check who wrote
its PR, as [Code that someone else wrote](others-code.md) says. Where `stack.py`
asks about commits, ask the user, and add `--authors-agreed` only if they agree.

`stack.py show <pr>` prints the stack that a PR is in, from the bottom up, or
`[]`.

## Without a GitHub stack

The extension may not be installed, or the repository may have no stacked PRs.
`stack.py link` and `stack.py checkout` then say that nothing was done, and why.
That isn't a failure, so carry on.

The upper PR just has the lower branch as its base. Don't rebase, retarget or
merge up any branch for it. Tell the user why there's no GitHub stack, and:

- to merge the lower PR first and delete its branch, so that GitHub points the
  upper one at the default branch
- which upper PRs don't have your latest changes to a lower branch

## Stack a new PR

After you open a PR with another PR's branch as its base, run
`stack.py link <lower-pr> <new-pr>`. If `<lower-pr>` is itself stacked but not
in a GitHub stack, give each PR below it too, from the bottom up.

A stack can't branch. If `link` says the lower PR isn't at the top, leave the
new PR out, and tell the user.

## Pulling a branch

If `stack.py show <pr>` prints `[]`, run `git pull --no-rebase`.

GitHub rebases the branches of a stack, such as when its bottom PR merges.
Pulling then would bring the old commits back. So for a branch in a stack, run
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

## After you push to a branch with PRs on it

Do this if `stack.py show <pr>` lists open PRs above yours. A PR is open if its
`state` is `open`.

1. In your PR's worktree, run `stack.py checkout <pr>`.
2. Give the branch of each open PR in the stack a [worktree](worktrees.md), and
   [pull it](#pulling-a-branch) there.
3. In your PR's worktree, run `stack.py rebase --upstack --no-trunk`, which
   rebases the branches above onto yours.
4. [Verify](verify.md) each branch that moved, in its worktree.
5. Run `stack.py push`.

Tell the user which PRs you rewrote. Each has new commits to review, and may
have lost its approval.

## Bringing a stack up to date

GitHub only merges a stack whose branches each hold the one below. So where a PR
in a stack conflicts, or a PR below it has merged and GitHub hasn't rebased the
rest, don't merge a branch into it. Do the steps above, with `stack.py rebase`
and no options in step 3.

## Conflicts in a rebase

`stack.py rebase` exits 3 at a conflict. In the worktree that it names, resolve
it so that both sides' changes still do what they were for, `git add` the files
and run `stack.py rebase --continue`. If that isn't clear, run
`stack.py rebase --abort` and ask the user.
