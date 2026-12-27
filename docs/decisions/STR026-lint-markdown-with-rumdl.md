---
id: STR026
status: accepted
date: 2026-12-27
scope:
  - .rumdl.toml
  - test/rumdl.json
  - packages/stream/lint.py
  - packages/stream/rumdl.py
tags: [lint, markdown, dependencies]
---

# Lint Markdown with rumdl, without Node.js

## Context

Prettier formatted the Markdown, and the few JSON and YAML files. It didn't lint
the Markdown, and it was the only thing that needed Node.js and `pnpm`.

## Decision

`rumdl` lints and formats the Markdown, and Prettier, Node.js and `pnpm` are
gone. `make setup` downloads the `rumdl` binary from the package that it
publishes to npm, and checks it against the checksum in
[`test/rumdl.json`](../../test/rumdl.json).

## Consequences

- Setup needs only Python.
- Lint finds faults in Markdown, not only its layout.
- Nothing checks the format of JSON and YAML files.
- We have our own code to install `rumdl`, and a new version needs a checksum
  for each platform.

## Rejected alternatives

- Keep Prettier for JSON and YAML: it keeps Node.js for very little.
- `rumdl` from PyPI, in `test/requirements.txt`: simpler, but its checksums
  couldn't be read, as PyPI was blocked where this was built.
