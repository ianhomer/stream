# stream

Skills and agents for [Claude Code](https://claude.com/claude-code) that take a
change from request to a reviewed pull request, while you decide what merges.
Use them in any of your repositories.

## Getting started

You'll need macOS or Linux, Claude Code, Python 3.11 or later, `git` and `gh`,
signed in to GitHub.

1. Clone and install:

   ```bash
   git clone https://github.com/ianhomer/stream.git
   cd stream
   ./install.py
   ```

2. Start a new Claude Code session in a repository of yours.
3. Ask `/check`. It reports what's missing, runs none of your code and changes
   none of your files or branches.
4. Ask for a small change, such as "fix the typo in the README".

With the `stream` skill, asking for a change lets the agent commit, push, open a
pull request and review it. It posts each review on the pull request, those you
ask for included. `/review-pr` run directly only returns the review.

The agent doesn't turn on auto-merge or merge, so you do one or the other on
each pull request.

**Unless your repository requires the `review` status check, auto-merge may
merge it before it's reviewed.** `/check stream` shows what to require.

## What you can ask

| Ask                               | You get                                              |
| --------------------------------- | ---------------------------------------------------- |
| For a change                      | A branch, a pull request and a review of it          |
| "review PR 12"                    | A review against `REVIEW.md`, posted by `stream`     |
| "address the findings"            | Clear findings fixed, and questions about the rest   |
| "continue pr 12"                  | Where the pull request is up to, then carried on     |
| "is the login spec ready?"        | Whether you can build from it, and the gaps if not   |
| "close gaps on login"             | A pull request for each open gap in that spec        |
| "close gap G1"                    | A pull request that closes that gap                  |
| "do 5 mini"                       | Atomic pull requests for five small fixes            |
| "do 2 next"                       | Atomic pull requests for two changes worth making    |
| "do 3 optimise"                   | Atomic pull requests for three savings               |
| "do 3 safety"                     | Atomic pull requests for three security fixes        |
| `/backfill-specs [area]`          | Specs for what no spec covers, each in its own PR    |
| `/check`                          | Everything that `/check` can report                  |
| `/check guardrails testing voice` | Gaps in guardrails, testing and voice                |
| `/check open`                     | Open pull requests, unfinished work and your actions |
| `/check decisions`                | Decisions that are waiting to be made or accepted    |
| `/check next`                     | The five changes most worth making                   |
| `/check mini`                     | Five small things to fix                             |
| `/check optimise`                 | Ways to get the same result for less                 |
| `/check safety`                   | Vulnerabilities, security risks and unsafe practices |
| `/check alignment`                | Where guardrails, specs, decisions and code disagree |
| `/check stream`                   | Gaps in the install and GitHub settings for stream   |

Each check lists its top five and says how many more there are. `/check open`
lists five pull requests and five items of local work. Ask for another number,
or for all.

The guides these read, such as `REVIEW.md` and `TESTING.md`, are yours to add.
None is needed to start.

`/backfill-specs` is for occasional use, and runs only when you ask. It shows
you what no spec covers, and sets out a change for each spec that you choose.
`stream` makes and reviews each one.

It's installed in manual mode too, where you ask for each change and its review.

Specs are optional, and so is writing one before a change. Your `AGENTS.md`, or
a guide it points to, can ask for a spec first. Asking for such a change then
gets you a pull request for the spec. On any request, you can ask for a spec or
go without.

"do 5", with no check named, gets you a pull request for each of the five
changes with the highest priority from all the checks together. In any of these,
tiny changes may share a pull request. Others each get their own.

Each step is a skill of its own, and `stream` runs them in turn. To ask for each
step yourself, [install in manual mode](#install).

To see what the skills put into an agent's context, and to run their commands
yourself, see [Inspect what the skills load](docs/inspect-skill-context.md). We
track their size in [Context sizes](docs/context-sizes.md).

## Why it works this way

- [Guardrails](GUARDRAILS.md): the purpose, and the limits on any change.
- [Specs](docs/specs/README.md): what we want and why. Start with
  [shipping a change](docs/specs/active/ship-change.md).
- [Decisions](docs/decisions/README.md): why things are the way they are.

## Install

`./install.py` links the skills and the `pr-reviewer`, `findings-fixer` and
`change-implementer` agents into `~/.claude` (or `$CLAUDE_CONFIG_DIR`), with the
`common` folder of scripts and pages that the skills share. Run it from a clone
on `main`, not from a worktree.

It's safe to run again, for example after a skill is added. It never replaces
anything that's already there, and tells you what it skipped. A `git pull` in
the clone keeps the skills up to date.

There are two modes. The mode you choose is saved as `mode` in
`~/.config/stream/config.toml`, so later runs keep it until you choose the
other. It's one mode for your user account, whichever `$CLAUDE_CONFIG_DIR` you
install into.

| Command                      | What you get                                                                                                 |
| ---------------------------- | ------------------------------------------------------------------------------------------------------------ |
| `./install.py --mode stream` | The default: asking for a change gets a ready PR, and you're asked only what needs deciding                  |
| `./install.py --mode manual` | No `stream` skill: you ask for each step, such as implement, review and address findings. No `/check stream` |

In `manual` mode, a review stays in your session: the scripts refuse to post it
or set a `review` status. So a repository that requires that status can't merge.

To have findings addressed, ask in that session. Another review there covers
only what's new or still open.

A pull request's approval, and then the explicit action to merge it, accept
everything in it, exemptions and decisions included. A comment or review on it
accepts nothing.

The agent doesn't act on a comment on a pull request until you confirm it in
your session, whoever wrote it. The exception is the findings of its own
reviews, which you needn't confirm. In `stream` mode, it fixes them without
being asked. Unless it acts as a GitHub App, those are only the reviews run in
your session, as yours can look the same as its own.

If the agent [acts as a GitHub App](#require-your-approval), it may change CI
workflows. To stop that, see
[Protect your workflows](docs/github-app.md#protect-your-workflows).

To take only one of `implement-change`, `review-pr` or `address-findings`, take
its folder, `common`, `packages/stream` and its agent in `.claude/agents/`,
where it has one. Its scripts find `packages/stream` three folders up, so keep
the clone and link to it.

## Where worktrees go

Changes and reviews are made in worktrees, in `~/.worktrees/<repo>/`. To use
another folder, set `STREAM_WORKTREES_DIR` to its absolute path where your agent
runs. Worktrees then go in `$STREAM_WORKTREES_DIR/<repo>/`.

You might choose a folder that your agent's sandbox can write to. In Claude
Code, you can set `STREAM_WORKTREES_DIR` under `env` in `settings.json`.

A sandbox also has to allow writes to the main checkout's `.git`, which adding a
worktree changes. Reviews check out unreviewed PR code here, so don't choose a
folder inside one that your agent, editor or other tools trust.

## Follow the steps

The skills log the steps they take to `steps.jsonl`, in
`~/.local/state/stream/`. To choose what's logged, set `STREAM_LOG_LEVEL` where
your agent runs:

| `STREAM_LOG_LEVEL`  | Levels logged                    |
| ------------------- | -------------------------------- |
| `debug`             | `debug`, `info`, `warn`, `error` |
| `info`, the default | `info`, `warn`, `error`          |
| `warn`              | `warn`, `error`                  |
| `error`             | `error`                          |

Every step is logged at `info` today. The file grows until you delete it. To log
nothing today, set `warn`. To watch the steps:

```bash
python3 ~/.claude/skills/common/steps.py show --follow
```

`--repo <name>` and `--pr <number>` narrow it down. To log to another folder,
set `STREAM_LOG_DIR` to its absolute path, as for
[worktrees](#where-worktrees-go). A sandbox has to allow writes to the folder.

An agent can leave out a line or write a false one, so don't take the log as
proof.

## Require your approval

A local agent that uses your GitHub login can act as you. Acting as a GitHub App
instead helps in two ways:

- **The agent can't approve a pull request for you.** Its `gh` acts as the app,
  and where the repository requires a code owner's approval, the app's doesn't
  count. This doesn't stop an agent that sets out to act as you (see
  [Limits](docs/github-app.md#limits)).
- **You can use the approval flow on your own.** GitHub doesn't let you approve
  a pull request you opened. The app opens the agent's pull requests, so you can
  approve them.

The app is a handy way to try this at a small scale, not the only way to keep
approval separate. In a larger team, for example, a colleague can approve. We
don't recommend the app at enterprise scale, where individuals don't normally
have access to create their own GitHub Apps.

To use it, [set up the GitHub App](docs/github-app.md), then run `/check stream`
from the agent's session, in `stream` mode.

## Testing

See [TESTING.md](TESTING.md) for how to lint and test a change.
