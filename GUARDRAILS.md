# Guardrails (`GUARDRAILS.md`)

Safety boundaries for this repository. They apply to every change, whether a
person or an agent makes it. [AGENTS.md](AGENTS.md) applies them when writing a
change and [REVIEW.md](REVIEW.md) when reviewing one.

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are used as defined in
[RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) and
[RFC 8174](https://www.rfc-editor.org/rfc/rfc8174).

---

## G1. Dependencies are pinned and listed in one place

A **dependency** is anything fetched from outside this repository to be
installed or run: packages, plugins, toolchains, installer scripts, downloaded
binaries, git clones, container images and CI actions.

### Pinning

- Every dependency MUST be pinned to an immutable or exact version:

  | Source                      | Pin                                    |
  | --------------------------- | -------------------------------------- |
  | Git repository, script, URL | Full commit SHA                        |
  | Downloaded binary           | Release version and checksum           |
  | Container image             | Digest (`image@sha256:...`)            |
  | CI action                   | Full commit SHA                        |
  | Language packages           | Exact version, or a committed lockfile |
  | Toolchains                  | Exact version                          |

- Branches, `HEAD`, `latest`, `stable`, `nightly`, version ranges and tags that
  can be moved MUST NOT be used as pins.
- A lockfile MUST be committed where the package manager supports one, and
  installs SHOULD refuse to change it (for example `--frozen-lockfile`).
- Upgrades MUST be a deliberate change to the pin in a commit. Scripts MUST NOT
  move a pin on their own.
- The upstream diff or release notes SHOULD be reviewed before a pin is changed.

### Where dependencies are listed

- Dependency lists MUST live in the manifests below. Scripts MUST read from a
  manifest and MUST NOT name packages or versions inline.
- A new manifest SHOULD NOT be added if an existing one can hold the entry.
- A new or renamed manifest MUST be added to this table in the same change.

| Manifest                                     | Lists                 |
| -------------------------------------------- | --------------------- |
| [`.node-version`](.node-version)             | Node.js version       |
| [`.python-version`](.python-version)         | Python version        |
| [`test/package.json`](test/package.json)     | Node packages, `pnpm` |
| [`test/pnpm-lock.yaml`](test/pnpm-lock.yaml) | Node lockfile         |

CI actions are listed in the workflows that use them, in `.github/workflows/`.

### Exclusions

The cases listed here are excluded from this guardrail. Anything not listed is
not excluded.

- A change MUST NOT add an exclusion or widen one.
- A change that touches an excluded dependency SHOULD fix it.
- A change that fixes an exclusion MUST remove it from this list.

| Where                          | Loads                                |
| ------------------------------ | ------------------------------------ |
| `.github/workflows/build.yaml` | `ubuntu-latest` runner and its tools |

These tools are expected to be on a machine already, and are the only ones that
are not dependencies here: `bash` and the POSIX utilities, `git`, `gh`, `make`
and `openssl`.
