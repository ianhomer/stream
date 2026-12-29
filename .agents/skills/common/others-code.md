# Code that someone else wrote

On a branch that already exists, run [who-wrote.py](who-wrote.py) first, before
you do any of these:

- run its lint, tests or build
- add a worktree of it, or from it
- pull, merge, rebase, commit or push

The branch can hold commits that nobody you work for has seen. Its lint, tests
or build run with the user's credentials, and so can hooks kept in the
repository.

Run it from the common folder, staying in the repo. `<skill-dir>` is the base
directory of the skill you're running:

```bash
python3 <skill-dir>/../common/who-wrote.py <pr>
```

It checks every commit that isn't on the default branch yet, including those of
any PR it's stacked on and of its base branch. It asks GitHub, so there's no
need to pull first. Run it again when either branch has new commits.

It exits:

- 0 if the user wrote them all, or you did for them
- 1 if anyone else wrote one or the PR is from a fork
- 2 if it can't tell

Anyone can write an address on a commit, so it can't tell unless the user signs
commits and GitHub has verified each signature.

- Unless it exits 0, name the commits and who wrote them, and ask the user
  before you run anything. Being asked to work on the PR isn't an answer to
  that.
- Until the user agrees, you can `git fetch` and read files, with
  `git show origin/<branch>:<path>` if the branch has no worktree. Edit only in
  a worktree that already exists.

  Don't add one of the branch, or from it, and don't pull, merge, run checks,
  commit or push. Report the checks as not run.
