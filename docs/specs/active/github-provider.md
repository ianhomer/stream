---
id: github-provider
status: active
date: 2026-12-31
scope:
  - .agents/skills/common/pr-data.py
  - .agents/skills/common/pr.py
  - .agents/skills/common/who-wrote.py
  - .agents/skills/stream/branch-rules.py
  - .agents/skills/stream/healthcheck.md
  - docs/github-app.md
  - packages/stream/branch_rules.py
  - packages/stream/owners.py
  - packages/stream/pr_*.py
  - packages/stream/status.py
  - packages/stream/unfinished.py
  - packages/stream/who_wrote.py
tags: [github, pull-request, settings, rulesets, codeowners, approval]
---

# Work with GitHub

## Need

The other specs hold for any git service provider. A developer whose repository
is on GitHub needs to know what they mean there.

## Requirements

- The git service provider that the other specs mean is GitHub.
- A pull request in them is what GitHub calls a pull request.
- Their provider settings are the repository's settings on GitHub, its rulesets
  included.

[The GitHub App guide](../../github-app.md) describes the approval setup there
is now. [STR009](../../decisions/STR009-call-github-only-through-scripts.md)
says why skills call GitHub only through scripts.

## Out of scope

- What we want on any git service provider, which the other specs cover.
- The identity the agent acts as, which
  [github-app-identity](github-app-identity.md) covers.

## Success

You can tell what each of the other specs means for a repository on GitHub.
