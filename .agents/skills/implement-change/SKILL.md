---
name: implement-change
description: Make a change to this repository on a new branch and open a pull request. Use whenever the user asks for a fix, feature, refactor, upgrade, config tweak, docs edit or any other change to files in this repository, even if they don't mention a branch or PR. Not for questions, reviews (review-pr) or review comments (address-findings).
---

# Implement Change

Every change goes through its own branch, worktree and pull request. This helps
us ship small changes often, and get feedback on each one quickly. Follow the
repository's `AGENTS.md` and `REVIEW.md`, and read its `TESTING.md` before
verifying, where it has them. Asking for a change is permission to commit, push,
open the PR and turn on [auto-merge](#auto-merge) without asking again.

In this skill, `<main-checkout>` is the first path that `git worktree list`
prints, and `<repo>` is its directory name. `<default>` is the repository's
default branch, often `main`. Get it with
`gh repo view --json defaultBranchRef -q .defaultBranchRef.name`.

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
only change to make there is bringing `<default>` up to date (step 2).

- Worktrees live in `~/.worktrees/<repo>/<type>-<short-name>`.
- Read, edit, verify and commit with paths inside the worktree. Use
  `git -C <dir>` or `cd <dir> && ...` in each command, as the shell may not stay
  there.
- `git worktree list` shows where each branch is checked out. A branch can only
  be checked out once, so reuse its worktree if it has one. If the main checkout
  has it, ask the user to switch that to `<default>` first.
- Once a PR is merged or closed, remove its worktree with
  `git worktree remove <dir>`. Don't add `--force`: if it refuses, there is
  uncommitted work, so leave it and tell the user.

## Code that someone else wrote

A branch that already exists can hold commits that nobody you work for has seen.
Running its lint, tests or build runs that code with the user's credentials, and
a pull, merge, commit or push can too, through hooks kept in the repository. So
before any of these, check who wrote every commit that isn't on the default
branch yet. That includes the commits of any unmerged PR it is stacked on.
GitHub lists them, so there is no need to pull first. Check again when the
branch has new commits:

```bash
git config user.email
gh pr view <pr> --json headRefOid -q .headRefOid
gh api --paginate \
  'repos/{owner}/{repo}/compare/<default-branch>...<head-sha>?per_page=100' \
  -q '.total_commits, (.commits[] | [.sha[0:7], .commit.author.email, .commit.committer.email, .commit.verification.verified] | @tsv)'
```

- A commit is the user's, or yours for them, when both the author and the
  committer have their email address. Anyone can write that address, so if the
  user signs commits (`git config commit.gpgsign` prints `true`), it must be
  verified too. The signature is the committer's, so on its own it doesn't show
  who the author is.
- Before merging a base that isn't the default branch, run the same comparison
  with the base branch's latest commit as `<head-sha>`, as it can have commits
  that the PR doesn't have yet.
- The number printed is how many commits there are. If fewer are listed, you
  can't tell.
- If any commit is someone else's, or you can't tell, name the commits and who
  wrote them, and ask the user before you run anything. Being asked to work on
  the PR isn't an answer to that.
- Until the user agrees, you can `git fetch`, read and edit files, but don't
  pull, merge, run checks, commit or push. Report the checks as not run.

## Auto-merge

Turn on auto-merge for each PR you open, when the change is done, as step 9
describes. The repository's rules decide what a PR needs before it merges. Where
they need nothing, it may merge at once, and that is fine.

Skip it if the user asked you not to, or the PR's base is not the default
branch.

Run `gh pr merge <pr> --auto --squash`. If it fails, leave the PR for the user
to merge and tell them why. Never merge it another way.

Before a follow-up to a PR that has auto-merge on, run
`gh pr merge <pr> --disable-auto`, so that it can't merge without the follow-up.
Turn it on again when the change is done.

## Steps

1. **Check the starting point.** Run `git worktree list`, and remove the
   [worktrees](#worktrees) of PRs that are merged or closed.
   - For a follow-up, check the PR is still open (`gh pr view <pr>`), check who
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
     ~/.worktrees/<repo>/<type>-<short-name> origin/<default>
   ```

   `<type>` is `fix`, `feat`, `refactor`, `docs` or `chore`. If the change needs
   an unmerged PR, use `origin/<that-branch>` in place of `origin/<default>`.

4. **Make the change.** Keep it to what was asked. Mention other problems you
   notice rather than fixing them. If you branched from an unmerged PR, first
   check who wrote it, as
   [Code that someone else wrote](#code-that-someone-else-wrote) says.
5. **Verify** as `TESTING.md` or `AGENTS.md` describes for the files changed,
   including what it says about worktrees. Run every check CI runs on those
   files that only reads or builds inside the worktree. CI is no substitute, as
   you don't wait for it. A check that installs, deploys, changes the machine or
   needs CI's secrets is one that can't run.
   - If a check's tool is missing, copy the manifest and lockfile that pin it on
     `<default>` to a temporary directory, install from them with a frozen
     lockfile and without install scripts, and run it from there. If `<default>`
     doesn't pin it that way, the check can't run.
   - If a check can't run, say which and why.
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
8. **Open the PR** with `gh pr create --base <default>`, using the commit style
   for the title and the description below. If the change needs an unmerged PR,
   use its branch as the `--base` instead of `<default>`. If the branch already
   has a PR, update its description with `gh pr edit` when it no longer matches.

   If a check couldn't run, look once at its result now (`gh pr checks <pr>`)
   and fix a failure before step 9. If it hasn't finished, report it as not run.
   Don't wait for it.

9. **Turn on [auto-merge](#auto-merge)** and **start a review** of a new PR,
   with the `review-pr` skill, passing only the PR number, only once you think
   the change is done. Each review costs tokens, so don't start one on work you
   expect to change. It is done when:
   - everything asked for on this PR is in it, with no further commits planned,
     including for requests that arrived while you were working
   - verification has run and nothing it found is left to fix
   - you aren't waiting on an answer from the user that could change it

   Don't ask whether it's done. If it isn't, start the review when it is. Skip
   the review if the user asked not to have one.

10. **Report** the PR URL, the worktree path, what changed, what was verified
    and what wasn't, without waiting for the review to finish. Say that the
    review has started, or that the PR still needs one (`review-pr`) before it
    can be merged. Say whether auto-merge is on. Don't merge the PR yourself,
    and never set the `review` commit status yourself. Don't wait for, watch or
    poll CI checks, as they are enforced at merge time. The one exception is
    step 8's look at a check you couldn't run.
11. **Address the reviews you start.** When the result of the review you started
    in step 9, on a PR you opened in step 8, arrives, pass it on. If it has
    findings, run the `address-findings` skill with the PR number and the
    review's URL, without being asked, and say that it is unattended. It fixes
    the clear ones among the findings your reviews raised that are still open,
    and asks the user about any that need a decision. Do the same for each
    re-review that follows from it, up to the
    [limit on rounds](../address-findings/SKILL.md#limit-on-rounds). Leave a
    review that the user or anyone else started until the user asks. Skip this
    if the user asked you not to.

## PR description

Write for someone who hasn't seen the conversation. Start with the point, use
plain words and short sentences, and leave out sections with nothing to say.

If the user makes an exemption from one of the repository's guides, such as a
guardrail or its voice, the description MUST say so in an `Exemptions` section,
which comes first so that the reviewer can't miss it. Only the user can make
one. It isn't an end state, so it says how it will end: what it covers is fixed
later, or the rule is changed. If the user didn't say which, ask. If the
exemption is long standing or wide ranging, also write a decision record in this
PR, where `AGENTS.md` says they go, with who made it, why and how it will end,
and link it. Mark the record accepted, as the user made it. If `AGENTS.md`
doesn't say, ask the user where to record it, and add that to `AGENTS.md` in
this PR.

```markdown
## Exemptions

- The rule it is from, where, who made it and why.
  - **Ends when:** what it covers is fixed, or the rule is changed, and how.
  - **Recorded:** for this change alone, or a link to its decision record.

## Why

The problem or request, in one to three sentences.

## What

- One bullet per change, saying what is different now.

## Testing

- What was tried that CI doesn't check, and the result.
- What wasn't tried.

## Manual steps

Commands the user needs to run themselves, such as cleaning up an existing
machine, in a `bash` block with a line on when and why.

## Notes

Anything else to know, such as risks.
```

Don't paste the diff, list every file or claim a check that wasn't run. Leave
out checks that CI runs, whether or not you ran them too, as CI reports them
itself.
