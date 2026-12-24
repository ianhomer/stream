# Run a local agent as a GitHub App

GitHub doesn't let you approve your own pull request. While an agent uses your
login, its PRs are yours. With this setup the agent pushes and opens PRs as a
GitHub App, so you can approve them as yourself.

| What the agent does             | Done as             |
| ------------------------------- | ------------------- |
| Commit and sign                 | You, as now         |
| Push, open PRs, comment, review | `<app-name>[bot]`   |
| Set the `review` status         | `<app-name>[bot]`   |
| Approve and merge               | You, in the browser |

Commits stay yours so that they are still signed, as a ruleset with "Require
signed commits" needs.

This guide is for Claude Code started from a terminal, on macOS or Linux, with
repositories on github.com. It needs `git`, `gh` and `openssl`.

**This is not a security boundary.** The agent runs as your user, so it could
still use your `gh` login or SSH key. It stops an agent from acting as you by
default, not one that sets out to. For a boundary, run the agent as another user
or in a container that has only the app's key.

## 1. Register the app

1. Open <https://github.com/settings/apps/new>.
2. Fill in:
   - **GitHub App name:** unique across GitHub, such as `<your-login>-agent`.
   - **Homepage URL:** any URL, such as your profile.
   - **Webhook:** untick **Active**.
   - **Where can this GitHub App be installed?** Only on this account.
3. Set these **Repository permissions**, and leave the rest as they are:

   | Permission      | Access         | Used to                         |
   | --------------- | -------------- | ------------------------------- |
   | Contents        | Read and write | Push branches, resolve threads  |
   | Pull requests   | Read and write | Open, review and comment on PRs |
   | Commit statuses | Read and write | Set the `review` status         |
   | Workflows       | Read and write | Push changes to CI workflows    |
   | Checks          | Read-only      | See CI results                  |
   | Actions         | Read-only      | Read the logs of failed CI runs |

   Leave out **Workflows** if the agent should never change CI. Don't grant
   **Administration**, which can change the rules that hold the agent back.

4. Select **Create GitHub App**.

## 2. Get the key and install the app

1. On the app's settings page, note the **Client ID**.
2. Create a private key on the same page. A `.pem` file downloads.
3. Select **Install App**, install it on your account and choose the
   repositories the agent may work in.
4. Note the number at the end of the page's URL,
   `https://github.com/settings/installations/<installation-id>`.
5. Store the key and the two ids, using your own file name and values:

   ```bash
   mkdir -p ~/.config/stream-agent/bin ~/.local/bin
   chmod 700 ~/.config/stream-agent
   mv ~/Downloads/<app-name>.<date>.private-key.pem \
     ~/.config/stream-agent/private-key.pem
   chmod 600 ~/.config/stream-agent/private-key.pem
   printf 'CLIENT_ID=%s\nINSTALLATION_ID=%s\n' '<client-id>' '<installation-id>' \
     > ~/.config/stream-agent/app.env
   ```

Never commit the key. Anyone who has it can act as the app.

## 3. Add the scripts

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
token=$(GH_TOKEN="$jwt" "${GH_REAL:?start with agent-claude}" api \
  --method POST -H "Authorization: Bearer $jwt" \
  "app/installations/$INSTALLATION_ID/access_tokens" --jq .token)
[ -n "$token" ]
printf '%s\n' "$token" >"$cache.$$"
mv "$cache.$$" "$cache"
printf '%s\n' "$token"
```

`~/.config/stream-agent/bin/gh` runs the real `gh` as the app. It stops if there
is no token, as `gh` would otherwise use your login:

```sh
#!/bin/sh
set -eu
token=$("$HOME/.config/stream-agent/bin/token")
[ -n "$token" ]
GH_TOKEN="$token" exec "${GH_REAL:?start with agent-claude}" "$@"
```

`~/.config/stream-agent/bin/git-credential-app` gives `git` the same token:

```sh
#!/bin/sh
[ "$1" = get ] || exit 0
token=$("$HOME/.config/stream-agent/bin/token") || exit 1
printf 'username=x-access-token\npassword=%s\n' "$token"
```

`~/.config/stream-agent/env.sh` keeps the `gh` above first on the `PATH`, as
your shell profile may reorder it. Claude Code runs this before each command:

```sh
export PATH="$HOME/.config/stream-agent/bin:$PATH"
```

`~/.local/bin/agent-claude` starts Claude Code as the app. The `git` settings
last only as long as the session, and leave your own config alone. They use
HTTPS in place of SSH, so your remotes don't change:

```sh
#!/bin/sh
set -eu
dir="$HOME/.config/stream-agent"
GH_REAL=${GH_REAL:-$(command -v gh)}
export GH_REAL
export PATH="$dir/bin:$PATH"
export CLAUDE_ENV_FILE="$dir/env.sh"

# Fail, rather than ask you for your own password
export GIT_TERMINAL_PROMPT=0
unset GIT_ASKPASS SSH_ASKPASS

export GIT_CONFIG_COUNT=4
export GIT_CONFIG_KEY_0=url.https://github.com/.insteadOf
export GIT_CONFIG_VALUE_0=git@github.com:
export GIT_CONFIG_KEY_1=url.https://github.com/.insteadOf
export GIT_CONFIG_VALUE_1=ssh://git@github.com/
# An empty value drops the helpers that hold your own login
export GIT_CONFIG_KEY_2=credential.https://github.com.helper
export GIT_CONFIG_VALUE_2=
export GIT_CONFIG_KEY_3=credential.https://github.com.helper
export GIT_CONFIG_VALUE_3="!$dir/bin/git-credential-app"

exec claude "$@"
```

Make them runnable:

```bash
chmod +x ~/.config/stream-agent/bin/* ~/.local/bin/agent-claude
```

## 4. Check it works

Run `agent-claude` in a repository the app is installed on. `~/.local/bin` must
be on your `PATH`. Then type each of these at its prompt:

| Command                                                             | Expect                            |
| ------------------------------------------------------------------- | --------------------------------- |
| `! command -v gh`                                                   | `.../.config/stream-agent/bin/gh` |
| `! gh api installation/repositories -q '.repositories[].full_name'` | The repositories you chose        |
| `! git remote get-url --push --all origin`                          | Only `https://github.com/` URLs   |
| `! git push --dry-run origin HEAD:refs/heads/app-test`              | No error                          |

Check the push URL in each repository the agent works in. Any other URL means it
may push over SSH, as you. To fix it:

- Remove any `insteadOf` or `pushInsteadOf` setting of yours that rewrites to
  SSH. This lists them: `git config --show-origin --get-regexp '^url\.'`
- Change a remote that uses an SSH host alias or `ssh.github.com` to
  `git@github.com:<owner>/<repo>.git`.

`gh auth status` and `gh api user` are no use here: an app is not a user.

Then ask the agent for a small change. The PR should be opened by
`<app-name>[bot]`, its commits should show **Verified**, and **Approve** should
be offered to you under **Files changed**.

## 5. Require your approval

Optional. In the repository's ruleset, under **Require a pull request before
merging**, set **Required approvals** to 1. The agent then can't merge its own
PR, as long as the app is not on the ruleset's bypass list.

This also applies to PRs you open yourself, which you can't approve. Open them
with the agent, or add yourself to the bypass list.

## Known gaps

- The `review-pr` and `address-findings` skills only trust comments from an
  owner, member or collaborator. GitHub doesn't label an app as one, so:
  - a re-review doesn't find the app's earlier review, and reviews the whole PR
    again, which costs more tokens
  - you can't decline a finding. Replying to it, or telling the agent, doesn't
    clear the `review` status. To merge anyway, you need to be on the ruleset's
    bypass list.
- A squash merged commit is authored by whoever opened the PR, so by the app.
- Claude Code on the web and the desktop app don't use these scripts.

## Undo

Run `claude` instead of `agent-claude` to work as yourself again. To remove the
app, delete it under [Developer settings](https://github.com/settings/apps),
then delete `~/.config/stream-agent` and `~/.local/bin/agent-claude`.
