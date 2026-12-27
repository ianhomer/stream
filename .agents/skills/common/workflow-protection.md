# Workflow protection

Don't suggest that the app is given the **Workflows** permission. The owner
keeps you from changing CI workflow files, so a push that was refused for them
was refused on purpose.

## Hand the push to the user

The user pushes instead, once they have seen what they are pushing. Do this
whichever permission the push was refused for.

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
      them to, as they push with their own access.

      Don't give a command or show the diff for this, as their check must not
      rely on you. Tell them that a changed workflow can run as soon as it
      arrives.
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
   [When the PR merged first](pushing.md#when-the-pr-merged-first) says. Then
   carry on from where you left off.
