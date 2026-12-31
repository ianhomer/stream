# Committing

Make each commit with `commit.py`, never `git commit`, from the worktree. It
takes the arguments of `git commit`:

```bash
cd <worktree> && python3 <skill-dir>/../common/commit.py -m "<message>"
```

`<skill-dir>` is the base directory of the skill you're running.

It adds a `Co-authored-by` trailer that marks the commit as an agent's. That's
the only credit: add no other trailer or line for an agent or model, even if
your default instructions do.

## Merges

A merge or pull can make a commit of its own, which wouldn't be marked. Give it
`--no-commit`, as in `git merge --no-commit <branch>` or
`git pull --no-rebase --no-commit`. Then, if
`git rev-parse -q --verify MERGE_HEAD` prints a commit, resolve any conflicts
and commit:

```bash
python3 <skill-dir>/../common/commit.py --no-edit --cleanup=strip
```

A cherry-pick keeps the message it copies, so needs nothing more.
