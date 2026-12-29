---
id: STR026
status: not-needed
date: 2026-12-27
scope:
  - .rumdl.toml
  - test/requirements.txt
  - packages/stream/lint.py
tags: [lint, markdown, dependencies]
---

# Lint Markdown with rumdl, without Node.js

This choice still holds, but never needed a record. Its reason is now in
[`.rumdl.toml`](../../../.rumdl.toml).

## Context

Prettier formatted the Markdown, and the few JSON and YAML files. It didn't lint
the Markdown, and it was the only thing that needed Node.js and `pnpm`.

## Decision

`rumdl` lints and formats the Markdown, and Prettier, Node.js and `pnpm` are
gone. `rumdl` is installed from PyPI as ruff is: `make setup` installs the
version that [`test/requirements.txt`](../../../test/requirements.txt) pins, and
checks it against the hashes there.

## Consequences

- Setup needs only Python.
- Lint finds faults in Markdown, not only its layout.
- Nothing checks the format of JSON and YAML files.
- A new version of `rumdl` needs a hash for each platform.

## Rejected alternatives

- Keep Prettier for JSON and YAML: it keeps Node.js for very little.
- The `rumdl` binary from its npm package: it needs our own code to download and
  check it.
