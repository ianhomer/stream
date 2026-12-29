# Stream healthcheck

The `check` skill reads this page for `check stream`. It's in the stream skill,
so that it's only available where that skill is installed.

Check that stream is installed and configured OK, and report what needs fixing:

1. **Install:** the skills and agents are linked into the user's Claude Code
   config, and this machine has what they need. It also says which
   [optional settings](#optional-settings) are on.
2. **GitHub:** the repository is configured as our standard says.

Run both, unless the user asks for only one. One that can't be checked doesn't
stop the other.

`check`'s [rules](../check/SKILL.md#rules) apply, such as how an exemption or a
rule of the repository's own counts
([what accepts one](../common/acceptance.md#accepting-a-change)).

## Never change the configuration

Never change a GitHub setting, ruleset or branch protection, even if you have
permission, or the user's request sounds like it asks for it. Don't send the API
anything that changes something.

The user makes the fixes. The GraphQL query that `installed.py` sends is a
`POST`, but it only reads.

## Steps

`<skill-dir>` is the base directory of the `check` skill, which reads this page.

1. **Check the install** with [installed.py](installed.py):

   ```bash
   python3 <skill-dir>/../stream/installed.py
   ```

   It exits 0 if nothing needs fixing and 1 if something does. Where
   `install.py` needs running, say to run it from the main checkout of the
   clone.

2. **Check GitHub** from the repository being set up, with
   [branch-rules.py](branch-rules.py):

   ```bash
   python3 <skill-dir>/../stream/branch-rules.py
   ```

   If the user names another repository, pass it as `owner/repo`:
   `python3 <skill-dir>/../stream/branch-rules.py owner/repo`.

   It exits 0 if everything passes, 1 if something needs fixing and 2 if it
   couldn't check.

3. **Report** as `check`'s [Report](../check/SKILL.md#report) says. Give a line
   for each part, the install first, starting with `OK`, `FIX` or `NOT CHECKED`,
   among the lines for the aspects.

   Then list every check that passed, a line each. Then list every
   [optional setting](#optional-settings), a line each, as on, off or not
   checked.

   Each `FIX`, `TIP` and thing not checked is a point, with the IDs,
   [priorities](../check/SKILL.md#priority) and
   [top five](../check/SKILL.md#how-many) that `check` gives points.

   For each `FIX`, say what to change, using what the script prints, and give
   any settings URL it prints. A `TIP` is a recommendation, not a failure: pass
   it on as one. A `SKIP` isn't checked.

   Never report `OK` for something you didn't check. The script doesn't know
   what the repository has recorded, so apply any exemption or rule of its own
   to what it prints. If it couldn't check, give the error and don't guess the
   result.

## Optional settings

`installed.py` prints a line for each, starting with `ON`, `OFF`, `SKIP` or
`FIX`:

| Setting            | On means                                               | Set by                              |
| ------------------ | ------------------------------------------------------ | ----------------------------------- |
| Stream mode        | The `stream` skill is installed                        | `install.py --mode`                 |
| Protect workflows  | The user asked to keep the GitHub App from changing CI | `install.py --protect-workflows`    |
| Step log           | The skills' steps are logged, in this session          | `STREAM_LOG_LEVEL`, `info` if unset |

They're the user's choice, so `ON` and `OFF` are neither a pass nor a failure.
Give them no ID or priority, and always list them all, whatever the
[top five](../check/SKILL.md#how-many) leaves out.

A `FIX` is a point. Only stream mode has one, where the skill is installed but
the saved mode is manual, so list it as on.

A `SKIP` isn't checked, so it's a point, unless a `FIX` already covers what's
wrong, as one does for stream mode. List that setting as not checked, but give
it no point of its own.

The protect workflows line also says whether the app can change workflow files,
with the setting on or off. It goes by the permissions of the app that `gh` is
signed in as.

Always pass that on, or that it couldn't be checked, which is a point. A `TIP`
says that protection is on but the app's permissions still allow the change.

## What is checked

The default branch needs active rulesets that, together:

| Rule                                   | Why                                           |
| -------------------------------------- | --------------------------------------------- |
| Require a check or an approval         | Something holds a merge back                  |
| Require a pull request before merging  | Nothing reaches the branch unreviewed         |
| Dismiss stale approvals on new commits | An approval covers only what was seen         |
| Require the `review` status check      | `stream` sets it when no findings are open    |
| Require the `lint` status check        | `lint` has run and passed                     |
| Require the `test` status check        | `test` has run and passed                     |
| Require signed commits                 | Shows who made each commit                    |

The repository needs CI jobs named `lint` and `test` before those checks are
required. Without its job a check never reports, and every merge is blocked. Say
so when reporting it.

Nothing that a repository records changes the first. A default branch that needs
no check or approval to merge is always a `FIX`. A change can then merge with
nothing to hold it back.

A required status check, approval, workflow, deployment, code scan or code
quality rule meets it. An approval that only some files need, from code owners
or named reviewers, doesn't.

Classic branch protection doesn't count, as the standard is a ruleset.

These repository settings are also recommended:

- Allow squash merging, as GitHub can't rebase onto a branch that requires
  signed commits.
- Disable merge commits, so that each PR lands without one.
- Default the squash commit message to the pull request title, so that history
  reads as the PRs do.
- Automatically delete head branches, so that merged branches don't pile up.
  When GitHub deletes one, it points any open PR based on it at that branch's
  own base. So a stacked PR doesn't merge into a branch that's finished with.

We take no view on requiring branches to be up to date before merging, so don't
check or recommend it, on or off. It's the owner's choice, and the stream flow
works either way:

- **On:** two PRs that each pass can't break the default branch together.
- **Off:** a PR that falls behind doesn't have to be updated and reviewed again.

## Recommended: the agent acts as a GitHub App

We recommend the setup in the [GitHub App guide](../../../docs/github-app.md),
so that only the user's approval lets an agent's change merge. The script checks
it, and reports what's missing as a `TIP`:

- `gh` acts as the app, and keeps no login of the user's.
- Where `git` pushes over HTTPS, it signs in as the app. Pushing over SSH as the
  user is fine, as the app still opens the PR and they approve it.
  - The first credential helper after an empty one must be set on
    `credential.https://github.com.helper`, so that `git` asks it for no other
    host.
  - It must be `stream-agent`'s, or lead to an app's token (`ghs_`) when the
    script runs `git credential fill` without prompts.
  - A later helper may give that token, where the first gives none.
  - The script never prints the token.
- The default branch requires a code owner's approval.
- Every file has an `@user` or `@team` owner that isn't a bot, and every line of
  the owners file can be read.
- A team counts only where GitHub lists a member of it. The script tries with
  the access that `gh` has, and the app is given no permission for it. Where the
  team can't be listed, this is a `SKIP`, which is a `TIP` where the approval
  isn't required.

The sign-in checks are of the checkout you run in, so run the check from the
agent's session. For a repository named as `owner/repo`, they're reported as
`SKIP`.

`branch-rules.py` can't see:

- the app's permissions
- the bypass list
- whether Actions can approve PRs
- whether an Actions secret holds a personal access token of the user's

The script lists these under `SKIP Check by hand that:`, a line each. With
protection on, the permission line includes Workflows.

Report every `SKIP` as not checked.

Where the [protect workflows line](#optional-settings) says whether the app can
change workflow files, that answers the Workflows part. Don't report that part
as not checked. The rest still is.
