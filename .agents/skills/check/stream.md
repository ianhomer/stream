# Stream

Check the repository's configuration against our standard one, and report what
needs fixing.

## Never change the configuration

You MUST NOT change any GitHub setting, ruleset or branch protection, even if
you have permission, or the user's request sounds like it asks for it. Don't
send anything but `GET` requests to the API. The user makes the fixes.

## Steps

1. **Run the checks** from the repository being set up, with
   [branch-rules.py](branch-rules.py) in this skill's base directory
   (`<skill-dir>`):

   ```bash
   python3 <skill-dir>/branch-rules.py
   ```

   If the user names another repository, pass it as `owner/repo`:
   `python3 <skill-dir>/branch-rules.py owner/repo`.

   It exits 0 if everything passes, 1 if something needs fixing and 2 if it
   could not check.

2. **Report** every check with its result. For each `FIX`, say what to change,
   using the line the script prints under it, and give the settings URL it
   prints. A `TIP` is a recommendation, not a failure: pass it on as one. The
   script doesn't know about decision records, so apply any
   [exemption or rule of the repository's own](SKILL.md#rules) to what it prints
   ([who can make one](../implement-change/owners.md)). If it could not check,
   give the error and don't guess the result.

## What is checked

The default branch needs active rulesets that, together:

| Rule                                   | Why                                           |
| -------------------------------------- | --------------------------------------------- |
| Require a check or an approval         | Something holds a merge back                  |
| Require a pull request before merging  | Nothing reaches the branch unreviewed         |
| Dismiss stale approvals on new commits | An approval covers only what was seen         |
| Require the `review` status check      | `review-pr` sets it when no findings are open |
| Require the `lint` status check        | `lint` has run and passed                     |
| Require the `test` status check        | `test` has run and passed                     |
| Require signed commits                 | Shows who made each commit                    |

The repository needs CI jobs named `lint` and `test` before those checks are
required. Without its job a check never reports, and every merge is blocked. Say
so when reporting it.

No decision record changes the first, as [the rules](SKILL.md#rules) say. A
required status check, approval, workflow, deployment, code scan or code quality
rule meets it. An approval that only some files need, from code owners or named
reviewers, doesn't.

Classic branch protection doesn't count, as the standard is a ruleset.

These repository settings are also recommended:

- Allow auto-merge, so that a PR merges as soon as its required checks pass.
- Allow squash merging, as GitHub can't rebase onto a branch that requires
  signed commits.
- Disable merge commits, so that each PR lands without one.
- Default the squash commit message to the pull request title, so that history
  reads as the PRs do.
- Require branches to be up to date before merging, so that two PRs can't break
  the default branch together. A PR that falls behind then waits until someone
  updates its branch, and has it reviewed again.

## Recommended: the agent acts as a GitHub App

We recommend the setup in the [GitHub App guide](../../../docs/github-app.md),
so that only your approval lets an agent's change merge. The script checks it,
and reports what is missing as a `TIP`:

- `gh` acts as the app, and keeps no login of yours.
- Where `git` pushes over HTTPS, it signs in as the app. Pushing over SSH as
  yourself is fine, as the app still opens the PR and you approve it.
- The default branch requires a code owner's approval.

The sign-in checks are of the checkout you run in, so run the check from the
agent's session. For a repository named as `owner/repo`, they are reported as
`SKIP`. The script can't see the app's permissions, the bypass list, whether
Actions can approve PRs or whether an Actions secret holds a personal access
token of yours. Report every `SKIP` as not checked.
