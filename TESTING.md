# Testing

This repository holds skills, agents and the Python behind their scripts. We
test it in two ways:

- [`lint.py`](test/scripts/lint.py) checks Python syntax and formatting,
  Markdown and [decision records](docs/decisions/README.md).
- `unittest` tests in `packages/tests/` cover the modules in `packages/stream/`.
  They also check what the skill files in `.agents/skills/` and the agent files
  in `.claude/agents/` say.

[CI](.github/workflows/build.yaml) runs both on every pull request, and on every
push to `main`.

Nothing tests what the skills do yet. [Try them](#trying-a-skill) by hand, and
if you've not tried a change to one, say so.

## Setup

You only need to do this once. Run commands from the root of the checkout.

1. Install the Python in [`.python-version`](.python-version). CI also tests on
   the oldest we support, in [`.python-version-min`](.python-version-min).
   **Changes your machine**
2. Install rumdl and ruff, in the main checkout. A worktree uses the main
   checkout's copy. **Changes your machine**\
   `make setup`\
   runs in: 1s once downloaded

## Full

To check everything, run each step in turn.

1. Lint every file\
   `make lint`\
   runs in: 1s
2. Test the modules\
   `make test`\
   runs in: 1s

## Selective

For quicker feedback, run the ones that match your change.

1. Fix formatting\
   `make lint-fix`\
   runs in: 1s
2. One check only\
   `python3 test/scripts/lint.py syntax`, or `format` or `records` in place of
   `syntax`\
   runs in: 1s
3. One test file only\
   `PYTHONPATH=packages python3 -m unittest tests.test_lint`\
   runs in: 1s
4. `packages/stream/branch_rules.py` changed: check this repository's rules,
   which only reads\
   `python3 .agents/skills/stream/branch-rules.py`\
   runs in: 1s
5. On the oldest Python, where you have it, for a change to Python. Run both
   with that version's `python3`.\
   `python3 test/scripts/lint.py syntax`\
   `python3 test/scripts/unit-tests.py`\
   runs in: 16s
6. Only what your branch changes, compared with `origin/main`. If your base is
   another branch, add `BASE=origin/<branch>`. Lint still checks every decision
   record.\
   `make lint-changed` or `make test-changed`\
   runs in: 1s

## Troubleshooting

### Testing in a worktree

Tests, lint and the scripts in a worktree use the worktree's files. That said,
installed skills don't, as they link to the main checkout.

### Testing from the install

To test this repository with the installed skills and agents, rather than the
checkout's own, run this from the root of the checkout:\
`claude --setting-sources user --append-system-prompt-file ./AGENTS.md`

`--setting-sources user` loads only your user settings, skills and agents, and
`--append-system-prompt-file` keeps the instructions in `AGENTS.md`.

For example, to test `--mode manual`:

1. Install in that mode, which is saved. **Changes your machine**\
   `<main-checkout>/install.py --mode manual`
2. Start a session with the command above.
3. If you use `stream` mode, put it back. **Changes your machine**\
   `<main-checkout>/install.py --mode stream`

### Trying a skill

This switches the main checkout, so every session runs the branch, with your
credentials. **Changes your machine**\
Only do this:

- when the user asks
- for a branch you trust
- with no other session using the checkout

1. Note the branch the main checkout is on\
   `git -C <main-checkout> branch --show-current`\
   If it prints nothing, the checkout isn't on a branch. Stop and ask the user.
2. Switch to the branch to try\
   `git -C <main-checkout> switch --detach <branch>`
3. For a new skill or agent, link it, which keeps your saved mode\
   `<main-checkout>/install.py`
4. Start a new session and use the skill.
5. Switch back to the branch from step 1\
   `git -C <main-checkout> switch <noted-branch>`
6. Delete any link that step 3 added for a skill or agent that branch doesn't
   have, as `install.py` doesn't remove them. Look in `~/.claude/skills/` and
   `~/.claude/agents/`, or under `$CLAUDE_CONFIG_DIR`.

### Lint problems

- **`rumdl not found` or `ruff not found`:** lint only uses the version that
  `test/requirements.txt` pins, whether `make setup` installed it or it's on
  `PATH`. Run `make setup` in the main checkout. If your branch changes the pin,
  run it in its worktree.
- **Python formatting fails:** `make lint-fix` runs `ruff format`.
- **Markdown lint fails:** `make lint-fix` fixes most of it. rumdl wraps
  Markdown, so don't wrap by hand. Its rules are in
  [`.rumdl.toml`](.rumdl.toml).

### Tests

- Tests MUST NOT reach GitHub or change the machine. Replace `run.output`, and
  use a temporary directory for files.
- Tests don't see your own or the system's Git config, so set what a test needs
  in the test.
- Tests don't have your GitHub login, and HTTP goes to a proxy that isn't there,
  so a test that misses a stand-in fails.
- A new test file goes in `packages/tests/` and is named `test_*.py`.
- List a test that reads files of the repository in `READS` in
  [`unit_tests.py`](packages/stream/unit_tests.py), or `make test-changed` can
  miss it.
