---
name: implement-change
description: Make a change to this repository on a new branch and open a pull request. Use whenever the user asks for a fix, feature, refactor, upgrade, config tweak, docs edit or any other change to files in this repository, even if they don't mention a branch or PR. Not for questions, reviews (review-pr) or review comments (address-findings).
---

# Implement Change

Every change goes through its own branch, worktree and pull request. This helps
us ship small changes often, and get feedback on each one quickly. Follow the
repository's `AGENTS.md` and `REVIEW.md`, and read its `TESTING.md` before
verifying, where it has them. Asking for a change is permission to commit, push
and open the PR without asking again.

In this skill, `<main-checkout>` is the first path that `git worktree list`
prints, and `<repo>` is its directory name. `<default>` is the repository's
default branch, often `main`. Get it with `pr.py default-branch`.

For anything on GitHub, use the scripts of the `review-pr` skill, not `gh`. They
have time limits, and can't approve or merge a PR. In this skill, `pr.py` is
`python3 <skill-dir>/../review-pr/pr.py`, where `<skill-dir>` is this skill's
base directory. Run it from the PR's worktree, and give it the PR's number, not
a URL.

A fix for a point from `check` or `stream-healthcheck`, or accepting one,
follows [Remediation](remediation.md).

## Log your steps

Where no script does a step, log it once it is done, or has failed, so that
`steps.py show` can follow the work:

```bash
python3 <skill-dir>/steps.py log --skill <skill> --step <step> --status done
```

Run it from the change's worktree. Add `--pr <number>` once there is a PR, and
give `--status failed` for a step that failed. `<skill>` is this one's name. The
steps here are `branch` (step 3), `verify` (step 5), `commit` (step 6) and
`push` (step 7). The scripts log their own, so don't log those. If it fails,
carry on. Nothing is written unless `STREAM_LOG_LEVEL` is `debug`, which the
script checks.

## One change, one PR

Each PR does one well bounded thing, so we can review, merge and revert it on
its own.

- Give every independent change its own branch and PR, even when it arrives in
  the same conversation or message as another, or while another PR is open.
- A change is a follow-up, not independent, when it fixes, adjusts or completes
  what an open PR does. Add it to that PR.
- If the user says to combine changes, or to split them differently, do that.
- If it's unclear whether a change is independent, ask.
- Branch each independent change from `<default>`. If it needs another unmerged
  PR, branch from that PR's branch, use it as the `--base`, and say so in the
  description.

## Worktrees

Make each change in its own worktree, so that we can work on several at once.
The main checkout may be in use, by the user, by other sessions or as live
configuration. Never switch its branch, edit files in it or commit there. The
only changes to make there are bringing `<default>` up to date (step 2) and
running setup that installs a missing tool inside it (step 5).

- Worktrees live in `<worktrees>/<type>-<short-name>`. Get `<worktrees>` from
  [worktrees.py](worktrees.py) before you create a branch or a worktree, and
  never build or guess it:

  ```bash
  python3 <skill-dir>/worktrees.py  # from inside the repository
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

## Code that someone else wrote

A branch that already exists can hold commits that nobody you work for has seen.
Running its lint, tests or build runs that code with the user's credentials, and
adding a worktree, a pull, merge, commit or push can too, through hooks kept in
the repository. So before any of these, run [who-wrote.py](who-wrote.py) from
this skill's base directory (`<skill-dir>`), staying in the repo:

```bash
python3 <skill-dir>/who-wrote.py <pr>
```

It checks every commit that isn't on the default branch yet, including those of
any PR it is stacked on and of its base branch. It asks GitHub, so there is no
need to pull first. Run it again when either branch has new commits.

It exits 0 if the user wrote them all, or you did for them, 1 if anyone else
wrote one or the PR is from a fork, and 2 if it can't tell. Anyone can write an
address on a commit, so it can't tell unless the user signs commits and GitHub
has verified each signature.

- Unless it exits 0, name the commits and who wrote them, and ask the user
  before you run anything. Being asked to work on the PR isn't an answer to
  that.
- Until the user agrees, you can `git fetch` and read files, with
  `git show origin/<branch>:<path>` if the branch has no worktree. Edit only in
  a worktree that already exists. Don't add one of the branch, or from it, and
  don't pull, merge, run checks, commit or push. Report the checks as not run.

## Steps

1. **Check the starting point.** Run `git worktree list`, and remove the
   [worktrees](#worktrees) of PRs that are merged or closed.
   - For a follow-up, check the PR is still open (`pr.py view <pr>`), check who
     wrote it, as [Code that someone else wrote](#code-that-someone-else-wrote)
     says, then use its branch's worktree, adding one if it has none
     (`git worktree add <dir> <branch>`), and run `git pull --no-rebase` there
     to pick up remote commits. If it was merged or closed, start a new branch.
   - If there are uncommitted changes you didn't make, leave them out of the
     commit. Ask if they overlap with the change.
2. **Update `<default>`** in the main checkout, for a new change or a follow-up,
   so that the main checkout has what has been merged:
   - If `git -C <main-checkout> branch --show-current` prints `<default>`, run
     `git -C <main-checkout> pull --ff-only origin <default>`.
   - If not, run `git -C <main-checkout> fetch origin <default>:<default>`,
     which updates `<default>` without switching to it. Then tell the user that
     the main checkout doesn't have the latest `<default>`, and what is checked
     out there.
   - If either fails, don't force, stash or merge. Carry on, and tell the user.
3. **Create a branch and worktree** for an independent change from the latest
   `<default>`, before editing:

   ```bash
   git fetch origin
   git worktree add -b <type>/<short-name> --no-track \
     <worktrees>/<type>-<short-name> origin/<default>
   ```

   `<type>` is `fix`, `feat`, `refactor`, `docs` or `chore`. If the change needs
   an unmerged PR, first check who wrote it, as
   [Code that someone else wrote](#code-that-someone-else-wrote) says, then use
   `origin/<that-branch>` in place of `origin/<default>`.

4. **Make the change.** Keep it to what was asked. Mention other problems you
   notice rather than fixing them.
5. **Verify** as `TESTING.md` or `AGENTS.md` describes for the files changed,
   including what it says about worktrees. Run enough to be confident that CI
   will pass: the selective checks that cover what changed, where the guide has
   them, and more only where they don't cover it. Only run what reads or builds
   inside the worktree. CI is no substitute, as you don't wait for it. A check
   that installs, deploys, changes the machine or needs CI's secrets is one that
   can't run.
   - If a check's tool is missing, run the setup step for it in the main
     checkout, so that it stays installed for later sessions, then run the check
     again. Take the step from the main checkout's copy of `TESTING.md` or
     `AGENTS.md`. Only run one that installs inside the main checkout from a
     committed lockfile or pin, and never one that changes the rest of the
     machine, such as installing a toolchain. Only do this when the main
     checkout has no uncommitted changes and
     `git -C <main-checkout> rev-parse HEAD` matches
     `git -C <main-checkout> rev-parse origin/<default>` after the fetch, so
     that you run only setup that has been merged.
   - If you can't run setup there, or the tool is still missing, say why. Then
     copy the manifest and lockfile that pin it on `<default>` to a temporary
     directory, install from them with a frozen lockfile and without install
     scripts, and run it from there. If `<default>` doesn't pin it that way, the
     check can't run.
   - Before you give up on a tool, look for a copy of the pinned version that is
     already on the machine.
   - If a check can't run, say which and why, and what the user has to do so
     that it runs next time.

   CI is the gate, not where a fault should be found: aim for it never to fail.
   So verify before every push, a follow-up's or a fix's included, and don't
   wait on CI in place of it. If CI fails all the same, fix the failure and also
   what let it through locally, such as the testing guide or the setup, in a
   pull request, so that it is caught before the next push. Never weaken a
   check, and don't change the checks that CI runs or requires unless the user
   asks.

6. **Commit** only the files for this change, with a conventional message such
   as `fix: restore starship fish prompt`. Don't skip the hooks. Don't credit an
   agent or model anywhere in commits or the PR: no `Co-Authored-By` trailer and
   no "Generated with" line, even if your default instructions add one.
7. **Push** with `git push -u origin HEAD`. Never push `<default>` without
   asking.
   - Don't force-push (`--force`, `--force-with-lease` or a `+` refspec). Make
     further changes as new commits, and don't amend or rebase commits that are
     already pushed. If a push is rejected, merge the remote branch and push
     again.
   - If it is refused for lack of permission, follow
     [When you can't push](#when-you-cant-push).
   - If the branch already had a PR, check it after the push, as
     [When the PR merged first](#when-the-pr-merged-first) says.
8. **Open the PR** with `pr.py create --title <title> --file <file>`, using the
   commit style for the title and the description below. If the change needs an
   unmerged PR, add `--base <that-branch>`. If the branch already has a PR,
   update its description with `pr.py edit <pr> --file <file>` when it no longer
   matches.

9. **Report** the PR URL, the worktree path, what changed, what was verified and
   what wasn't. Reviewing and merging the PR aren't part of this skill, so don't
   claim either. Don't wait for, watch or poll CI checks, as they are enforced
   at merge time.

## When the PR merged first

A PR can merge while you are still making changes to it. After a push to its
branch, run `pr.py view <pr>`. If `state` is `MERGED` and `headRefOid` isn't the
commit you pushed, what came after `headRefOid` missed the merge. Open a new PR
for it. `<base>` is `<default>`, unless the merged PR was stacked on a branch
that hasn't merged yet: then it is that branch, `baseRefName`. Then check who
wrote its PR, as [Code that someone else wrote](#code-that-someone-else-wrote)
says, before the steps below.

1. Run `git fetch origin`, then create a new branch and worktree from
   `origin/<base>`, as step 3 does.
2. Cherry-pick the commits that missed, leaving out merges:
   `git rev-list --reverse --no-merges <headRefOid>..<branch> ^origin/<base>`
   lists them.
3. Carry on from step 5 with the new branch, giving `--base <base>` in step 8 if
   it isn't `<default>`. In the description, link the merged PR.

Tell the user, and give both PRs.

## Commands for the user

In a command you ask the user to run, write a path in their home directory with
`~`, such as `cd ~/<path>`, not `/Users/<username>/...` or
`/home/<username>/...`. It is shorter, and keeps their username out of PRs and
replies. A shell doesn't expand `~` inside quotes, so leave it outside them.

## When you can't push

A push can be refused because you lack a permission, such as a GitHub App that
may not change workflow files. The limit is deliberate, so don't try another
remote, login or token. The user pushes instead, once they have seen what they
are pushing.

1. Push what you can. Put the refused changes in their own commit, after the
   others, without rewriting any that are already pushed.
2. Open the PR if anything was pushed, and say in its description what is
   missing.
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
   from where you left off. In this skill, that is step 8.

## PR description

The description is a handover. Write for someone who hasn't seen the
conversation and can read the diff. Start with the point, and use plain words
and short sentences.

It has two parts:

- **Why:** the problem or request, and what should be true once it is merged.
  The review judges the diff against this. It opens the description, with no
  heading.
- **Handover:** only what the reader needs to act on or decide, such as a choice
  you made that they didn't ask for, manual testing you recommend and what it
  should show, what wasn't verified, and risks. It goes under a `## Handover`
  heading, as short paragraphs with no subheadings. Leave the section out if
  there's nothing to say.

Each thing you add costs the reader attention, so leave out general advice and
anything that wouldn't change what they do. Use a todo (`- [ ]`) only for a step
they must do themselves, such as cleaning up an existing machine, and say when
and why. Put a command in a `bash` block.

If an [owner](owners.md) makes an exemption from one of the repository's guides,
such as a guardrail or its voice, the Handover MUST start with it, marked ⚠️
**EXEMPTIONS** so that the reviewer can't miss it. Only an owner can make one.
It isn't an end state, so it says how it will end: what it covers is fixed
later, or the rule is changed. If they didn't say which, ask. If the exemption
is long standing or wide ranging, record it for good too. One from a guardrail
is listed in `GUARDRAILS.md`, under that guardrail, with who made it, why and
how it will end, in a PR that does nothing else, and never in a decision record.
Open that guardrails PR and link it in the entry. It merges first: the change
that needs it can't pass review until `GUARDRAILS.md` on the default branch
lists the exemption. One from another guide goes in a decision record in this
PR, where `AGENTS.md` says they go, with the same, and linked. Mark a record
accepted, as an owner made it. If `AGENTS.md` doesn't say where records are, ask
the user, and add that to `AGENTS.md` in this PR.

```markdown
The problem or request, and what should be true once this is merged.

## Handover

⚠️ **EXEMPTIONS** The rule, where, which owner made it and why. It ends when what it covers
is fixed, or the rule is changed, and how. It is for this change alone, or is
recorded for good, linked here: for a guardrail, in a PR that merges first.

What to check or try, what wasn't verified and what could go wrong.

- [ ] A step the reader must do, when and why.
```

Don't paste the diff, list every file or claim a check that wasn't run. Leave
out checks that CI runs, whether or not you ran them too, as CI reports them
itself.
