---
name: implement-change
description: Make a change to this repository on a new branch and open a pull request. Use whenever the user asks for a fix, feature, refactor, upgrade, config tweak, docs edit or any other change to files in this repository, even if they don't mention a branch or PR. Not for questions, reviews or review comments. It can't see the conversation, so pass as arguments the whole request and what was said that bears on it, such as choices made, answers, and the open PR that it follows up.
context: fork
agent: change-implementer
---

# Implement change

This runs in a subagent that can't see the conversation or ask the user
questions. All it has from the conversation is the skill's arguments.

You can't ask or tell the user. Where a step, or a page it links to, says to,
put it in the report (step 9).

Leave what depends on the answer undone, and carry on with the rest.

Every change goes through its own branch, worktree and pull request. This helps
us ship small changes often, and get feedback on each one quickly.

Follow the repository's `AGENTS.md` and `REVIEW.md`, and read its `TESTING.md`
before verifying, where it has them. Asking for a change is permission to
commit, push and open the PR without asking again.

In this skill:

- `<main-checkout>` is the first path that `git worktree list` prints
- `<worktrees>` is what `python3 <skill-dir>/../common/worktrees.py` prints
- `<default>` is the repository's default branch, often `main`, which
  `pr.py default-branch` prints

For anything on GitHub, use the scripts in the [common](../common) folder, not
`gh`. They have time limits, and can't approve or merge a PR.

In this skill, `pr.py` is `python3 <skill-dir>/../common/pr.py`, where
`<skill-dir>` is this skill's base directory. Run it from the PR's worktree, and
give it the PR's number, not a URL.

Write any command for the user to run as
[Commands for the user](../common/commands.md) says.

A fix for a point from `check`, or accepting one, follows
[Remediation](../common/remediation.md).

## Log your steps

[Log](../common/logging.md) these steps: `branch` (step 3), `verify` (step 5),
`commit` (step 6) and `push` (step 7).

## One change, one PR

Each PR does one well bounded thing, so we can review, merge and revert it on
its own.

- Give every independent change its own branch and PR. Do so even when it
  arrives in the same conversation or message as another, or while another PR is
  open.

  Only tiny changes, each a line or two that needs no thought to review, such as
  a typo or a broken link, may share one. Never bundle others because they came
  from one request or check.
- A change is a follow-up, not independent, when it fixes, adjusts or completes
  what an open PR does. Add it to that PR.
- If the user says to combine changes, or to split them differently, do that.
- If it's unclear whether a change is independent, ask.
- Branch each independent change from `<default>`. If it needs another unmerged
  PR, branch from that PR's branch, use it as the `--base`, and say so in the
  description.

## Specs

If the repository's `AGENTS.md` says where its specs are, follow the guide there
on how to find them and which ones bind. Where there's no guide, treat each spec
that covers the change as binding, unless it says it isn't agreed. If
`AGENTS.md` doesn't say where they are, skip this section.

- Before you edit, read each spec that binds and covers the change, and keep to
  it. Look for both of these, and look again if the change grows:
  - the paths you'll change, including files you'll add
  - the behaviour you'll change, as a spec can cover it without naming its paths
- If the request goes against one that binds, leave that part undone. Ask about
  it in the report, naming the spec and quoting the requirement. Don't change
  the spec to fit.

  Where the arguments show that the user was told of the conflict and still
  wants the change, make it. Say in the description which requirement it goes
  against.
- If the user asked to change the spec, do so. List it in the description, as
  [PR description](../common/pr-description.md#guardrails-specs-and-decisions)
  says.
- If the change completes an item of a spec's work, update the spec in the same
  PR, as any guide says. Change only that item in the work list, so that PRs
  built side by side don't conflict.

  If the guide allows it, make the spec `active` in this PR too. Do so if the
  requirements are met, and every other item is done on the default branch or
  dropped by the user.

  Say in the description which items the user dropped. Remove or reword any
  requirement that only a dropped item would have met, as the user says. If they
  haven't said how, or a requirement isn't met, leave the spec `wip` and ask in
  the report.

## Decisions

Follow [Decision records](../common/decisions.md). If the repository keeps none,
as [When this applies](../common/decisions.md#when-this-applies) says, skip this
section unless the user asked for a record. Don't draft one unasked, or name a
choice as needing one.

- Before you edit, read each decision that binds and covers the change, and keep
  to it. Look by the paths and the behaviour you'll change, and look again if
  the change grows.
- If the request goes against one, leave that part undone. Ask in the report
  whether to make it a one-off or a reversal, as
  [Making a change](../common/decisions.md#making-a-change) describes them. Name
  the record and quote what it says.
- If a decision disagrees with a spec that binds, leave what depends on it
  undone. Ask in the report which to follow, naming and quoting both.
- Where the arguments show that the user was told of the conflict and chose, do
  as they chose. Say so in the description.
- If the change makes a choice that needs a record, draft it in the same PR. The
  repository's guidance decides which choices need one and who writes it, or
  else [the defaults](../common/decisions.md#which-choices-need-a-record), which
  say not to draft one in doubt.
- Where you're in doubt and draft none, name the choice in the description. Go
  without a record where the user said to, and say so there.
- If the change makes a record untrue without reversing it, correct those facts
  in the repository's way.
- End a decision only where the user asked, or where the
  [Safeguards](../common/decisions.md#safeguards) allow it without.
- Where records are kept outside the repository, follow
  [Records kept elsewhere](../common/decisions.md#records-kept-elsewhere). Don't
  draft one in the repository either.

[PR description](../common/pr-description.md#guardrails-specs-and-decisions)
says what to say there about decisions.

## Steps

1. **Check the starting point.** Run `git worktree list`, and remove the
   [worktrees](../common/worktrees.md) of PRs that are merged or closed.
   - For a follow-up:
     1. Check the PR is still open (`pr.py view <pr>`). If it was merged or
        closed, start a new branch.
     2. Check who wrote it, as
        [Code that someone else wrote](../common/others-code.md) says.
     3. Use its branch's worktree, adding one if it has none
        (`git worktree add <dir> <branch>`).
     4. Run `git pull --no-rebase` there to pick up remote commits.
   - If there are uncommitted changes you didn't make, leave them out of the
     commit. Ask if they overlap with the change.
2. **Update `<default>`** in the main checkout, for a new change or a follow-up,
   so that the main checkout has what has been merged:
   - If `git -C <main-checkout> branch --show-current` prints `<default>`, run
     `git -C <main-checkout> pull --ff-only origin <default>`.
   - If not, run `git -C <main-checkout> fetch origin <default>:<default>`,
     which updates `<default>` without switching to it. Then tell the user that
     the main checkout doesn't have the latest `<default>`, and what's checked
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
   [Code that someone else wrote](../common/others-code.md) says, then use
   `origin/<that-branch>` in place of `origin/<default>`.

4. **Make the change.** First find the [specs](#specs) and
   [decisions](#decisions) that it has to keep to. Keep it to what was asked.
   Mention other problems you notice rather than fixing them.
5. **Verify** the change, as [Verify](../common/verify.md) says.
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
   - If it's refused for lack of permission, follow
     [When you can't push](../common/pushing.md#when-you-cant-push). Then carry
     on with step 8 if the branch is on the remote.
   - If the branch already had a PR, check it after the push, as
     [When the PR merged first](../common/pushing.md#when-the-pr-merged-first)
     says.
8. **Open the PR** with `pr.py create --title <title> --file <file>`, using the
   commit style for the title, and a description. If the change needs an
   unmerged PR, add `--base <that-branch>`.

   Never turn on auto-merge. The user turns it on, or merges, on each PR.

   If the branch already has a PR, update its description with
   `pr.py edit <pr> --file <file>` when it no longer matches, or has hard
   breaks, but only if it's
   [yours to change](../common/pr-description.md#whose-you-may-change). If it
   isn't, tell the user what's out of date.

   Write the description as [PR description](../common/pr-description.md) says.

9. **Report** the PR URL, the branch, the worktree path, what changed, what was
   verified and what wasn't, with any questions. Reviewing and merging the PR
   aren't part of this skill, so don't claim either. Don't wait for, watch or
   poll CI checks, as they're enforced at merge time.
