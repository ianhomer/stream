---
id: STR032
status: accepted
date: 2026-12-29
scope:
  - .agents/skills/**
  - packages/stream/stack.py
  - packages/stream/gh-stack.json
tags: [github, stacked-prs, dependencies, force-push]
---

# Stack PRs with GitHub's gh-stack extension

## Context

The skills could open a PR on another PR's branch, and did nothing to keep the
two right afterwards. GitHub has stacked PRs, with a `gh` extension that rebases
the branches above a change and pushes them. That needs a force-push, which the
skills didn't allow.

The user asked for `gh stack`, accepted the new dependency and agreed to
`--force-with-lease`.

## Decision

The skills use `gh-stack` through [`stack.py`](../../packages/stream/stack.py),
which:

- runs only the build whose checksum is in
  [`gh-stack.json`](../../packages/stream/gh-stack.json)
- runs only its commands to link, check out, rebase and push, so never one that
  merges a stack
- rewrites only a stack's branches, never the default branch, and with
  `--force-with-lease`
- refuses a rewrite where a remote branch has commits that the local one never
  had, or someone other than the user wrote a commit and they haven't agreed

Every other ban on force-pushing stays.

Where the extension can't be used, the upper PR has the lower branch as its
base, and the skills do nothing more to keep it up to date.

## Consequences

- A change to a lower PR reaches those above it as new commits that replace the
  old ones, so each needs reviewing again.
- The extension leases a branch against what it has just fetched, so the lease
  alone would overwrite others' commits. `stack.py` checks first, though a
  commit pushed between its check and the push can still be lost.
- You install the extension yourself. An upgrade is a change to the manifest.
- A new version needs checking against what `stack.py` relies on, such as the
  JSON that `view` prints.

## Rejected alternatives

- Merge each lower branch into the ones above, with no force-push. GitHub only
  merges a stack with a linear history between its branches, and it's our own
  logic to maintain.
- `gh stack submit`: it turns off auto-merge on PRs that have it, and writes its
  own titles and descriptions.
- `gh stack sync`: it pushes in the same step as it rebases, so nothing is
  verified in between.
- Keep our own upkeep for where there's no extension: two ways to maintain.
