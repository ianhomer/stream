---
id: STR027
status: accepted
date: 2026-12-27
scope:
  - install.py
  - packages/stream/install.py
  - packages/stream/agent.py
  - packages/stream/app_setup.py
  - packages/stream/refused_push.py
  - .agents/skills/common/workflow-protection.md
  - docs/github-app.md
tags: [github, ci, security, install, autonomy]
---

# Protect CI workflows only when asked

## Context

The GitHub App had no Workflows permission, so the agent couldn't push a change
to CI. That was too much friction as a default. We may still want to try a
stricter setup.

## Decision

The guide grants the app Workflows: Read and write. Protecting workflows is
opt-in: leave that permission out, and run `install.py --protect-workflows`,
which is remembered until `--no-protect-workflows`. It is kept in
`~/.config/stream-agent/config.toml`, which later settings can join. The
standard library can't write TOML, so `install.py` edits only that key.

## Consequences

- The agent can change CI like any other file, and the change still needs
  approval to merge.
- A workflow on a pushed branch runs before anyone approves it, so by default
  the agent can read or use the repository's secrets. It can also go beyond the
  app's own permissions: ask for more for its `GITHUB_TOKEN` with
  `permissions:`, even where the default is read-only, get cloud credentials
  over OIDC with `id-token: write`, and run on self-hosted runners.
- GitHub enforces the protection, through the app's permissions. The setting
  only changes what `install.py` and `/check stream` say, and what the skills
  read.
- What the skills say of protection is in a page of its own, which
  `refused-push.py` names only when a push is refused and the setting is on, or
  can't be read. Otherwise it takes none of the agent's context.
- The steps that hand a refused push to the user are on that page too. With
  protection off, the agent only says why a push was refused, whatever the
  reason.
- An app registered without the permission stays protected until its owner adds
  it.

## Rejected alternatives

- Protect by default: too much friction.
- An empty file that marks protection as on: an odd way to keep a setting, and
  each new one would need another file.
- JSON: TOML suits Python better, and takes comments.
- Drop the protection: we want to be able to try it.
- Forget the setting on the next install, as with `--mode`: `/check stream`
  would stop checking a protection that you still want.
