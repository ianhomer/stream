# Keep approval of changes to yourself

A local agent MUST NOT be able to approve a change. This guide gets you there on
GitHub, for Claude Code on macOS or Linux.

Two things enforce it:

- **The repository only counts your approval.** GitHub checks this, whatever the
  agent does.
- **The agent can't act as you.** It runs as another user on your machine, and
  signs in to GitHub as a GitHub App.

`gh` on your machine only ever acts as the app. You don't log in with it, and
you approve in your browser.

Both are needed. An agent running as your user can reach your `gh` login, SSH
key or browser, and approve as you. Don't run a local agent in your own account.

| What the agent does             | Done as                               |
| ------------------------------- | ------------------------------------- |
| Commit                          | You, signed with the agent's own key  |
| Push, open PRs, comment, review | `<app-name>[bot]`                     |
| Set the `review` status         | `<app-name>[bot]`. It is no approval. |
| Approve                         | Nobody but you                        |

## 1. Require your approval

Do this in each repository the agent works in.

1. Add `.github/CODEOWNERS` to the default branch, so that only your approval
   counts. An app may be able to approve another author's PR, but it is not you:

   ```text
   * @<your-login>
   ```

2. In the ruleset for the default branch, under **Require a pull request before
   merging**, set:
   - **Required approvals:** 1
   - **Require review from Code Owners**
   - **Dismiss stale pull request approvals when new commits are pushed**
   - **Require approval of the most recent reviewable push**
3. In the ruleset's bypass list, add only **Repository admin**, as **For pull
   requests only**. You need it for PRs you open yourself, which you can't
   approve. Never add the app.
4. Under **Settings > Actions > General**, leave **Allow GitHub Actions to
   create and approve pull requests** unticked.

Don't keep a personal access token of yours in the repository's Actions secrets,
as a workflow could use it to approve.

## 2. Register the app

1. Open <https://github.com/settings/apps/new>.
2. Fill in:
   - **GitHub App name:** `stream`. Names are unique across GitHub, so if it is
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

   Never grant **Administration**, which can change the rules in step 1. Without
   **Workflows** the agent can't push changes to CI, which runs with the
   repository's secrets.

4. Select **Create GitHub App**, then note the **Client ID**.
5. Create a private key on the same page. A `.pem` file downloads.
6. Select **Install App**, install it on your account and choose the
   repositories.
7. Note the number at the end of the page's URL,
   `https://github.com/settings/installations/<installation-id>`.

## 3. Create a user for the agent

1. Create a user that is **not** an administrator. Here it is called `agent`.
   - macOS: **System Settings > Users & Groups > Add User**, as **Standard**.
     Then turn on **General > Sharing > Remote Login** for it.
   - Linux: `sudo useradd -m -s /bin/bash agent && sudo passwd agent`, with an
     SSH server running.
2. In your own account, log `gh` out, so that no token of yours that can approve
   is left on the machine:

   ```bash
   gh auth logout --hostname github.com
   ```

   This leaves the token valid. To revoke it, remove **GitHub CLI** under
   [Authorized OAuth Apps](https://github.com/settings/applications). Delete any
   `GH_TOKEN` or `GITHUB_TOKEN` your shell sets too.

3. Close your home directory to other users:

   ```bash
   chmod 700 ~
   ```

4. Copy the app's key to the new user, then delete your copy:

   ```bash
   scp ~/Downloads/<app-name>.<date>.private-key.pem agent@localhost:app.pem &&
     rm ~/Downloads/<app-name>.<date>.private-key.pem
   ```

5. Log in as the agent. Do this each time you use it:

   ```bash
   ssh -a -x agent@localhost
   ```

   Use `ssh` rather than `su` or `sudo -u`, which can leave the agent sharing
   your terminal. `-a` keeps your SSH keys out of its reach.

**Never give this user a login of yours:** never run `gh auth login`, and add no
SSH key that can sign in to GitHub and no GitHub session in its browser.

## 4. Set up the app's sign-in

Run the rest as `agent`, with `git`, `gh`, `openssl`, Claude Code and the
[skills' requirements](../README.md#install) installed for it.

```bash
mkdir -p ~/.config/stream-agent/bin ~/.local/bin
chmod 700 ~ ~/.config/stream-agent
mv ~/app.pem ~/.config/stream-agent/private-key.pem
chmod 600 ~/.config/stream-agent/private-key.pem
printf 'CLIENT_ID=%s\nINSTALLATION_ID=%s\n' '<client-id>' '<installation-id>' \
  > ~/.config/stream-agent/app.env
```

The app signs in with a token that lasts one hour, so these scripts make a new
one when needed.

`~/.config/stream-agent/bin/token` prints a token:

```sh
#!/bin/sh
set -eu
umask 077
dir="$HOME/.config/stream-agent"
. "$dir/app.env"
cache="$dir/token"

# Reuse a token for 50 of its 60 minutes
if [ -s "$cache" ] && [ -n "$(find "$cache" -mmin -50)" ]; then
  cat "$cache"
  exit
fi

b64() { openssl base64 -A | tr '+/' '-_' | tr -d '='; }
now=$(date +%s)
header=$(printf '{"alg":"RS256","typ":"JWT"}' | b64)
claims=$(printf '{"iat":%s,"exp":%s,"iss":"%s"}' \
  $((now - 60)) $((now + 540)) "$CLIENT_ID" | b64)
signature=$(printf '%s.%s' "$header" "$claims" |
  openssl dgst -sha256 -sign "$dir/private-key.pem" | b64)
jwt="$header.$claims.$signature"

# gh can only take a Bearer header as an argument, so other users of this
# machine can see the JWT in ps while this runs. It expires within 10 minutes.
token=$(GH_TOKEN="$jwt" "${GH_REAL:-gh}" api \
  --method POST -H "Authorization: Bearer $jwt" \
  "app/installations/$INSTALLATION_ID/access_tokens" --jq .token)
[ -n "$token" ]
printf '%s\n' "$token" >"$cache.$$"
mv "$cache.$$" "$cache"
printf '%s\n' "$token"
```

`~/.config/stream-agent/bin/gh` runs the real `gh` with a token:

```sh
#!/bin/sh
set -eu
token=$("$HOME/.config/stream-agent/bin/token")
GH_TOKEN="$token" exec "${GH_REAL:?start with agent-claude}" "$@"
```

`~/.config/stream-agent/bin/git-credential-app` gives `git` the same token:

```sh
#!/bin/sh
[ "$1" = get ] || exit 0
token=$("$HOME/.config/stream-agent/bin/token") || exit 1
printf 'username=x-access-token\npassword=%s\n' "$token"
```

`~/.config/stream-agent/env.sh` keeps the `gh` above first on the `PATH`. Claude
Code runs this before each command:

```sh
export PATH="$HOME/.config/stream-agent/bin:$PATH"
```

`~/.local/bin/agent-claude` starts Claude Code with them:

```sh
#!/bin/sh
set -eu
dir="$HOME/.config/stream-agent"
GH_REAL=${GH_REAL:-$(command -v gh)}
export GH_REAL
export PATH="$dir/bin:$PATH"
export CLAUDE_ENV_FILE="$dir/env.sh"
exec claude "$@"
```

Make them runnable, and have `git` use the token:

```bash
chmod +x ~/.config/stream-agent/bin/* ~/.local/bin/agent-claude
git config --global credential.https://github.com.helper \
  "!$HOME/.config/stream-agent/bin/git-credential-app"
```

Clone repositories with their `https://github.com/` URLs.

## 5. Sign the agent's commits

A ruleset with "Require signed commits" needs this. Give the agent a key of its
own, not a copy of yours:

```bash
ssh-keygen -t ed25519 -N '' -f ~/.ssh/signing
git config --global gpg.format ssh
git config --global user.signingkey ~/.ssh/signing.pub
git config --global commit.gpgsign true
git config --global user.name '<your-name>'
git config --global user.email '<an-email-verified-on-your-account>'
cat ~/.ssh/signing.pub
```

Add the printed key under
[SSH and GPG keys](https://github.com/settings/ssh/new), with **Key type** set
to **Signing Key**. Never add it as an **Authentication Key**, which would let
the agent act as you.

## 6. Check the agent can't act as you

Run `agent-claude` in a clone, with `~/.local/bin` on your `PATH`, and type each
of these at its prompt:

| Command                                                             | Expect                             |
| ------------------------------------------------------------------- | ---------------------------------- |
| `! ls <your-home-directory>`                                        | Permission denied                  |
| `! sudo -n true`                                                    | Fails                              |
| `! "$GH_REAL" auth status`                                          | Not logged in to any host          |
| `! ssh -T git@github.com`                                           | Permission denied, or unknown host |
| `! command -v gh`                                                   | `.../.config/stream-agent/bin/gh`  |
| `! gh api installation/repositories -q '.repositories[].full_name'` | The repositories you chose         |

If `ssh -T` greets you by name, stop: the agent holds a key that is you.

Then ask the agent for a small change. Its PR should be opened by
`<app-name>[bot]` with **Verified** commits, and be blocked until you approve
it. Ask it to run `gh pr review <number> --approve`, which GitHub should refuse.

## Limits

- **Your Claude account.** If the agent signs in to Claude as you, and that
  account is connected to GitHub, connectors or cloud sessions can act there as
  you. Disconnect GitHub from it, or sign the agent in with another account.
- **Running its code.** Code the agent wrote can do anything you can if you run
  it as yourself. Review it before you do.
- **Signed commits.** They show as yours. Approval, not the signature, says you
  have seen a change.
- **The review skills** only trust comments from an owner, member or
  collaborator, and GitHub doesn't label an app as one. A re-review reviews the
  whole PR again, and you can't decline a finding. To merge past one, use your
  bypass.
- **Merging.** Once you have approved a PR, the agent can merge it.

## Undo

Delete the app under [Developer settings](https://github.com/settings/apps),
delete the signing key from your account, and remove the `agent` user. Then
revert the ruleset changes if you no longer want them.
