# Agent and user permission separation

Stop a local agent merging a change without your approval. Here's how to set
that up on GitHub, for any agent that runs on macOS or Linux. See
[Limits](#limits) for what it doesn't stop.

The agent signs in to GitHub as a GitHub App, and the repository only counts
your approval. `stream-agent` gives the agent a `gh` and `git` that act as the
app, and you approve in your browser. It doesn't start the agent, so you can use
it with whichever one you like.

| What the agent does       | Done as                              |
| ------------------------- | ------------------------------------ |
| Commit                    | You, signed as your commits are      |
| Push over HTTPS           | `<app-name>[bot]`                    |
| Push over SSH             | You                                  |
| Open PRs, comment, review | `<app-name>[bot]`                    |
| Set the `review` status   | `<app-name>[bot]`. It's no approval. |
| Approve                   | Nobody but you                       |

GitHub's self-approval rule goes by who opened the PR, not who the commits are
attributed to. The app opens the agent's PRs, so you can approve them, even
though their commits are yours.

## 1. Register the app

1. Open <https://github.com/settings/apps/new>.
2. Fill in:
   - **GitHub App name:** `stream`. Names are unique across GitHub, so if it's
     taken, use `<your-login>-stream`.
   - **Homepage URL:** any URL, such as your profile.
   - **Webhook:** untick **Active**.
   - **Where can this GitHub App be installed?** Only on this account.
3. Set these **Repository permissions**, and leave the rest as they are:

   | Permission      | Access         | Used to                         |
   | --------------- | -------------- | ------------------------------- |
   | Contents        | Read and write | Push branches, resolve threads  |
   | Pull requests   | Read and write | Open, review and comment on PRs |
   | Commit statuses | Read and write | Set the `review` status         |
   | Checks          | Read-only      | See CI results                  |
   | Actions         | Read-only      | Read the logs of failed CI runs |
   | Workflows       | Read and write | Push changes to CI workflows    |

   The organisation permission **Members: Read-only** is only needed if you run
   `./install.py --team-owners`, to count team members as owners, adding
   `--mode standalone` if that's how you installed.

   Never grant **Administration**, which can change the rules in step 2. See
   [Limits](#limits) for the risk of **Workflows**, and
   [protect your workflows](#protect-your-workflows) to stop it.

4. Select **Create GitHub App**, then note the **Client ID**. To give the app a
   logo, upload [`logo.png`](logo.png) under **Display information** on the same
   page.
5. Create a private key on the same page. A `.pem` file downloads.
6. Select **Install App**, install it on your account and choose the
   repositories.
7. Note the number at the end of the page's URL,
   `https://github.com/settings/installations/<installation-id>`.

### Protect your workflows

This is off unless you turn it on. It takes both of these:

1. Leave **Workflows** out of the app's permissions, or remove it. GitHub then
   refuses the app's pushes that change workflow files.
2. From the main checkout of your clone of this repository, run
   `./install.py --protect-workflows`, adding `--mode standalone` if that's how
   you installed.

The setting is kept as `protect_workflows = true` in
`~/.config/stream-agent/config.toml`, so later installs keep it. To turn it off,
run `./install.py --no-protect-workflows` and grant the permission.

In `stream` mode, `/check stream` says whether the app can change workflows,
whether or not you protect them. It goes by the permissions that the app asks
for, so it can be ahead of an installation that has yet to accept one.

### Add the permission to an existing app

An app without **Workflows** stays that way until you add it:

1. Under [Developer settings](https://github.com/settings/apps), edit the app,
   and under **Permissions & events** set **Workflows** to **Read and write**.
2. Under [Installations](https://github.com/settings/installations), select the
   app's **Configure**, and accept the new permission.

A token made before then doesn't have it. The next one does, within an hour.

## 2. Require your approval

Do this in each repository that the agent works in.

1. Add `.github/CODEOWNERS` to the default branch, so that only your approval
   counts. An app may be able to approve another author's PR, but it isn't you:

   ```text
   * @<your-login>
   ```

2. In the ruleset for the default branch, under
   **Require a pull request before merging**, set:
   - **Required approvals:** 1
   - **Require review from Code Owners**
   - **Dismiss stale pull request approvals when new commits are pushed**
3. In the ruleset's bypass list, add only **Repository admin**, as
   **For pull requests only**. You need it for PRs you open yourself, which you
   can't approve. Never add the app.
4. To have an approved PR merge by itself, tick **Allow auto-merge** under
   **Settings > General**.
5. Under **Settings > Actions > General**, leave
   **Allow GitHub Actions to create and approve pull requests** unticked.

Don't keep a personal access token of yours in the repository's Actions secrets,
as a workflow could use it to approve.

## 3. Set up the app's sign-in

You need `git`, `gh`, `openssl` and Python 3.11 or later installed.

1. Log `gh` out, so that the agent can't use your login to approve:

   ```bash
   gh auth logout --hostname github.com
   ```

   This leaves the token valid. To revoke it, remove **GitHub CLI** under
   [Authorized OAuth Apps](https://github.com/settings/applications). Delete any
   `GH_TOKEN` or `GITHUB_TOKEN` your shell sets too.

2. Store the key and the two ids:

   ```bash
   mkdir -p ~/.config/stream-agent ~/.local/bin
   chmod 700 ~/.config/stream-agent
   mv ~/Downloads/<app-name>.<date>.private-key.pem \
     ~/.config/stream-agent/private-key.pem
   chmod 600 ~/.config/stream-agent/private-key.pem
   printf 'CLIENT_ID=%s\nINSTALLATION_ID=%s\n' '<client-id>' '<installation-id>' \
     > ~/.config/stream-agent/app.env
   ```

3. From the root of your clone of this repository, wherever it is, link
   [`agent.py`](../agent.py):

   ```bash
   ln -s "$PWD/agent.py" ~/.local/bin/stream-agent
   ```

4. Have `git` sign in as the app. The empty value stops a system helper, such as
   the macOS keychain, from keeping a token after it expires:

   ```bash
   git config --global --replace-all credential.https://github.com.helper ''
   git config --global --add credential.https://github.com.helper \
     "!$HOME/.local/bin/stream-agent credential"
   ```

The app's tokens last one hour, and the script makes new ones as they're needed.
The script gives one to `git` for `https://github.com` only. Keep the helper on
that URL, as above, and don't set it as `credential.helper`.

A clone with an `https://github.com/` URL pushes as the app. A clone that uses
SSH pushes as you, which is fine: the app still opens the PR, so your approval
still guards the merge.

A push as you can do what you can, though, so it can change workflows even if
you [protect them](#protect-your-workflows). To have the app push too, change
the URL:

```bash
git remote set-url origin https://github.com/<owner>/<repo>.git
```

If your ruleset has "Require signed commits", you need
[commit signing](https://docs.github.com/en/authentication/managing-commit-signature-verification/signing-commits)
set up.

## 4. Connect your agent

`stream-agent` has these commands. Use the ones that suit your agent:

| Command                       | Does                                                   |
| ----------------------------- | ------------------------------------------------------ |
| `stream-agent env`            | Prints shell code that puts the app's `gh` first       |
| `stream-agent gh <arguments>` | Runs `gh` as the app                                   |
| `stream-agent credential get` | Gives `git` the app's login, as set up in step 3       |
| `stream-agent token`          | Prints a token, for other tools that call GitHub's API |

For an agent that runs shell commands, start it from a shell that has the app's
`gh`. In `bash` or `zsh`:

```bash
(stream-agent token >/dev/null && code=$(stream-agent env) &&
  eval "$code" && <your-agent>)
```

It stops before your agent if the app isn't set up. The brackets leave your own
shell's `gh` as it was.

A shell profile can reorder `PATH` again. If your agent can run shell code
before each command, have it run the output of `stream-agent env` there too.

### In a sandbox

The sandbox needs to read `~/.config/stream-agent`, and to write only to its
`cache` directory, where the token is kept. Don't let it write to the rest, as
`bin/gh` there also runs outside the sandbox, and `config.toml` holds your
settings. Run `stream-agent env` before the sandbox starts, which makes `bin/gh`
and `cache`.

A sandbox that reads the whole directory reads `private-key.pem` too. With it,
the agent can make its own tokens, even after the sandbox ends, until you delete
the key in the app's settings.

To keep it from the agent, deny reads of that file, if your sandbox can, and run
`stream-agent token` before it starts. `stream-agent` then stops working inside
once that token is 50 minutes old.

If you set `GH_CONFIG_DIR` to a directory in there for the sandbox, make it
first, and let the sandbox write to that too.

## 5. Check it works

`gh auth status` should say that you aren't logged in to any host. Then start
your agent as in step 4, in a clone, with `~/.local/bin` on your `PATH`, and
have it run each of these:

| Command                                                           | Expect                            |
| ----------------------------------------------------------------- | --------------------------------- |
| `command -v gh`                                                   | `.../.config/stream-agent/bin/gh` |
| `gh api installation/repositories -q '.repositories[].full_name'` | The repositories you chose        |

If all's good, ask the agent for a small change. Its PR should be opened by
`<app-name>[bot]`, and be blocked until you approve it.

If you sign your commits, they should show as **Verified**. Ask it to run
`gh pr review <number> --approve`, which GitHub should refuse.

## Limits

- **One user.** The agent runs as you, so this doesn't stop an agent that sets
  out to act as you. Unless you've sandboxed it appropriately, it can reach your
  SSH keys, your browser's GitHub session and anything else you can.
- **Your own `git`.** The settings above are global, so your pushes to
  `https://github.com/` URLs are made as the app too. Your pushes and private
  fetches fail for repositories without the app.

  If you [protect your workflows](#protect-your-workflows), your pushes that
  change them are refused too.
- **Workflows.** Unless you protect them, the agent can push a workflow that
  runs before you approve anything. Such a workflow can:
  - read the repository's Actions secrets
  - ask with `permissions:` for more than the app has, such as `packages`,
    `deployments` or `actions` write for its `GITHUB_TOKEN`, even where the
    default is read-only
  - get cloud credentials over OIDC with `id-token: write`, where your cloud
    trusts the branch
  - run on your self-hosted runners
- **Your agent's account.** Your agent's provider account may be connected to
  GitHub. If the agent signs in to it as you, the provider's connectors or cloud
  sessions can act there as you.

  Disconnect GitHub from it, or sign the agent in with another account.
- **Signed commits.** They show as yours. Approval, not the signature, says
  you've seen a change.
- **The review skills** only trust an
  [owner](decisions/STR029-pr-approval-is-enough-unless-installed-with-comment-for-accept.md),
  and an app is never one. The app's own reviews and findings still count, so a
  re-review covers only what's new, and the findings can be addressed. To
  decline a finding, comment on the PR yourself.
- **Merging.** Once you've approved a PR, the agent can merge it. The `stream`
  skill turns on auto-merge, so your approval merges the PR once its required
  checks pass.

## Undo

To back this out, delete the app under
[Developer settings](https://github.com/settings/apps) and remove the
`git config` settings above. Then revert the ruleset changes if you no longer
want them.
