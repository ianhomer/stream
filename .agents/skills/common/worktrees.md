# Worktrees

`<main-checkout>` is the first path that `git worktree list` prints, and
`<default>` is the repository's default branch, which
`python3 <skill-dir>/../common/pr.py default-branch` prints. `<skill-dir>` is
the base directory of the skill you are running.

Make each change in its own worktree, so that we can work on several at once.
The main checkout may be in use, by the user, by other sessions or as live
configuration.

Never switch its branch, edit files in it or commit there. The only changes to
make there are bringing `<default>` up to date and running setup that installs a
missing tool inside it.

- Worktrees live in `<worktrees>/<type>-<short-name>`. Get `<worktrees>` from
  [worktrees.py](worktrees.py) before you create a branch or a worktree, and
  never build or guess it:

  ```bash
  python3 <skill-dir>/../common/worktrees.py  # from inside the repository
  ```

  If it fails, tell the user what it printed, and stop. Don't use another
  folder.

- Read, edit, verify and commit with paths inside the worktree. Use
  `git -C <dir>` or `cd <dir> && ...` in each command, as the shell may not stay
  there.
- `git worktree list` shows where each branch is checked out. A branch can only
  be checked out once, so reuse its worktree if it has one. If the main checkout
  has it, ask the user to switch that to `<default>` first.
- Leave the worktrees in `pr-*-review` directories there. They belong to
  reviews, which remove them.
- Once a PR is merged or closed, remove its worktree with
  `git worktree remove <dir>`. Don't add `--force`: if it refuses, there is
  uncommitted work, so leave it and tell the user.
