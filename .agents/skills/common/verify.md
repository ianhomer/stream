# Verify

`<main-checkout>` is the first path that `git worktree list` prints, and
`<default>` is the repository's default branch, which
`python3 <skill-dir>/../common/pr.py default-branch` prints. `<skill-dir>` is
the base directory of the skill you are running.

Verify as `TESTING.md` or `AGENTS.md` describes for the files changed, including
what it says about worktrees. Run enough to be confident that CI will pass: the
selective checks that cover what changed, where the guide has them, and more
only where they don't cover it. Only run what reads or builds inside the
worktree. CI is no substitute, as you don't wait for it. A check that installs,
deploys, changes the machine or needs CI's secrets is one that can't run.

- If a check's tool is missing, run the setup step for it in the main checkout,
  so that it stays installed for later sessions, then run the check again. Take
  the step from the main checkout's copy of `TESTING.md` or `AGENTS.md`. Only
  run one that installs inside the main checkout from a committed lockfile or
  pin, and never one that changes the rest of the machine, such as installing a
  toolchain. Only do this when the main checkout has no uncommitted changes and
  `git -C <main-checkout> rev-parse HEAD` matches
  `git -C <main-checkout> rev-parse origin/<default>` after the fetch, so that
  you run only setup that has been merged.
- If you can't run setup there, or the tool is still missing, say why. Then copy
  the manifest and lockfile that pin it on `<default>` to a temporary directory,
  install from them with a frozen lockfile and without install scripts, and run
  it from there. If `<default>` doesn't pin it that way, the check can't run.
- Before you give up on a tool, look for a copy of the pinned version that is
  already on the machine.
- If a check can't run, say which and why, and what the user has to do so that
  it runs next time.

CI is the gate, not where a fault should be found: aim for it never to fail. So
verify before every push, a follow-up's or a fix's included, and don't wait on
CI in place of it. If CI fails all the same, fix the failure and also what let
it through locally, such as the testing guide or the setup, in a pull request,
so that it is caught before the next push. Never weaken a check, and don't
change the checks that CI runs or requires unless the user asks.
