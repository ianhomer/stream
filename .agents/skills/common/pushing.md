# Pushing

In this page, `pr.py` is `python3 <skill-dir>/../common/pr.py`, where
`<skill-dir>` is the base directory of the skill you are running.

## When the PR merged first

A PR can merge while you are still making changes to it. After a push to its
branch, run `pr.py view <pr>`. If `state` is `MERGED` and `headRefOid` isn't the
commit you pushed, what came after `headRefOid` missed the merge. Open a new PR
for it. `<base>` is `<default>`, unless the merged PR was stacked on a branch
that hasn't merged yet: then it is that branch, `baseRefName`. Then check who
wrote its PR, as [Code that someone else wrote](others-code.md) says, before the
steps below.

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
   it isn't `<default>`. Add `--auto-merge` only if you were asked to turn on
   auto-merge for a new PR. In its [description](pr-description.md), link the
   merged PR.

Tell the user, and give both PRs.

## When you can't push

A push can be refused because you lack a permission, such as a GitHub App that
may not change workflow files. The limit may be deliberate, so don't try another
remote, login or token. The user pushes instead, once they have seen what they
are pushing. Where workflow files were refused, mention that an owner can add
the **Workflows** permission to the app, unless they protect workflows.

1. Push what you can. Put the refused changes in their own commit, after the
   others, without rewriting any that are already pushed.
2. Open the PR if anything was pushed, without `--auto-merge`, and say in its
   description what is missing.
3. Set the branch's upstream, so that a plain `git push` works, whether or not
   the branch is on the remote yet:

   ```bash
   git -C <worktree> config branch.<branch>.remote origin
   git -C <worktree> config branch.<branch>.merge refs/heads/<branch>
   ```

4. Say why the push was refused, and give the user these steps, filled in.
   1. Change to the worktree:

      ```bash
      cd <worktree>
      ```

   2. Inspect what `<sha>` adds to `<pushed>`, in the git tool they prefer. Ask
      them to, as they push with their own access, and a changed workflow can
      run as soon as it arrives. Don't give a command or show the diff for this,
      as their check must not rely on you.
   3. Push:

      ```bash
      git -c url.git@<host>:.insteadOf=https://<host>/ push
      ```

   `<sha>` is the commit to push, the worktree's `HEAD`, so don't commit there
   until they have pushed. `<pushed>` is `origin/<branch>`, or the base, such as
   `origin/<default>`, if the branch isn't on the remote yet.

   `insteadOf` only rewrites a URL that starts exactly as it says. Copy the
   start of `git config --get remote.origin.url`, up to the path, into its
   value, including any `user@`.

   `insteadOf` pushes over SSH for this command only, as an HTTPS push may sign
   in as you were just refused. Tell them to run it in their own terminal, not
   through your session, which may rewrite SSH to HTTPS.

5. When they say they have pushed, run `git fetch origin` and check that
   `origin/<branch>` has `<sha>`. If the branch already had a PR, check it as
   [When the PR merged first](#when-the-pr-merged-first) says. Then carry on
   from where you left off.
