# Pushing

In this page, `pr.py` is `python3 <skill-dir>/../common/pr.py`, where
`<skill-dir>` is the base directory of the skill you're running.

## When the PR merged first

A PR can merge while you're still making changes to it. After a push to its
branch, run `pr.py view <pr>`. If `state` is `MERGED` and `headRefOid` isn't the
commit you pushed, what came after `headRefOid` missed the merge.

Open a new PR for it. `<base>` is `<default>`, unless the merged PR was stacked
on a branch that hasn't merged yet: then it's that branch, `baseRefName`. Then
check who wrote its PR, as [Code that someone else wrote](others-code.md) says,
before the steps below.

1. Run `git fetch origin`, then create a new branch and [worktree](worktrees.md)
   from `origin/<base>`:

   ```bash
   git worktree add -b <type>/<short-name> --no-track \
     <worktrees>/<type>-<short-name> origin/<base>
   ```

2. Cherry-pick the commits that missed, leaving out merges:
   `git rev-list --reverse --no-merges <headRefOid>..<branch> ^origin/<base>`
   lists them.
3. [Verify](verify.md), push with `git push -u origin HEAD`, and open the PR
   with `pr.py create --title <title> --file <file>`, adding `--base <base>` if
   it isn't `<default>`. In its [description](pr-description.md), link the
   merged PR.

   If the push is refused for lack of permission, follow
   [When you can't push](#when-you-cant-push). Open the PR only once the branch
   is on the remote.

Tell the user, and give both PRs.

## When you can't push

Don't try another remote, login or token when a push is refused for lack of a
permission, as the limit may be deliberate. Say why the push was refused. Then
run `python3 <skill-dir>/../common/refused-push.py`, and follow any page that it
prints.
