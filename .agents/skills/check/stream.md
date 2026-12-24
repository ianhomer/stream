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
   prints. A `TIP` is a recommendation, not a failure: pass it on as one. If it
   could not check, give the error and don't guess the result.

## What is checked

The default branch needs active rulesets that, together:

| Rule                                   | Why                                           |
| -------------------------------------- | --------------------------------------------- |
| Require a pull request before merging  | Nothing reaches the branch unreviewed         |
| Dismiss stale approvals on new commits | An approval covers only what was seen         |
| Require the `review` status check      | `review-pr` sets it when no findings are open |
| Require the `lint` status check        | `lint` has run and passed                     |
| Require signed commits                 | Shows who made each commit                    |

The repository needs a CI job named `lint` before that check is required.
Without one the check never reports, and every merge is blocked. Say so when
reporting it.

Classic branch protection doesn't count, as the standard is a ruleset.

Requiring approval of the most recent reviewable push is also recommended, so
that whoever pushed last can't be the approver. It goes by who pushed, not who
wrote the commits. If you push to a PR yourself, someone else has to approve it,
or you use a ruleset bypass.

These repository settings are also recommended:

- Allow auto-merge, so that a PR merges as soon as its required checks pass.
- Allow squash merging, as GitHub can't rebase onto a branch that requires
  signed commits.
- Disable merge commits, so that each PR lands without one.
- Default the squash commit message to the pull request title, so that history
  reads as the PRs do.
