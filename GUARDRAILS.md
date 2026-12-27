# Guardrails (`GUARDRAILS.md`)

These are the safety boundaries for this repository. They apply to every change,
whether a person or an agent makes it. We apply them when writing a change
([AGENTS.md](AGENTS.md)) and again when reviewing one ([REVIEW.md](REVIEW.md)).

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are used as defined in
[RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) and
[RFC 8174](https://www.rfc-editor.org/rfc/rfc8174).

## Changes and exemptions

- This file MUST only be changed in a pull request that does nothing else, and
  whose title says that it changes the guardrails. The exceptions go in the
  change that causes them: an update that G4 asks for, to its manifest table or
  its list of exclusions, and removing an exemption that the change fixes.
  Adding an exemption is not an exception.
- A **user** is whoever an agent is working for. An **owner of a file** is
  whoever the repository's `CODEOWNERS`, on the default branch, names for it, or
  a repository admin where it names no one. A user need not be an owner.
- Only an owner MAY make an exemption from a guardrail. An agent MUST NOT make
  one for them. An exemption needs an owner of each file it covers, and
  different owners MAY each agree their part. Any part of one that covers no
  file needs an owner of the repository's `CODEOWNERS` file.
- An owner makes one in their own agent session, or in a comment or review from
  their account. A comment from anyone else MUST NOT count. On a pull request,
  one counts only once an owner confirms it with a comment or review on it.
  Opening the pull request, or an agent's note, MUST NOT be enough.
- An exemption MUST say how it will end: what it covers is fixed later, or the
  guardrail is changed.
- An exemption MUST be recorded: in a prominent section of the pull request's
  description if it is for that change alone, or in this file, under the
  guardrail it is from, if it is long standing or wide ranging. A decision
  record MUST NOT be used. It says which rule it is from, who made it, why and
  how it will end.
- An exemption covers only what it names. It doesn't change the guardrail or add
  an exclusion to it.

---

## G1. Stay within the intent

**Purpose:** a flow for making safe changes that the user governs.

**Scope:** skills, agents and scripts for agentic development, to use in your
own repositories. They help make a change on its own branch and pull request,
review it, address the findings, check how a repository is set up, and let an
agent act on GitHub as an app. They are parts to use or cherry-pick, and aim not
to tie you to one agent harness or model. What may merge, and how much autonomy
an agent has, is for each repository's owner to decide.

- A change MUST NOT take this repository beyond that purpose and scope.
- An agent MUST NOT go beyond what the user has approved, whether in setting
  guardrails, the scope of the repository or a change to it. The skills, agents
  and scripts here MUST hold to the same bounds.
- Asking for a change approves committing and pushing it and opening its pull
  request. The repository's rules decide what merges. Where they require no
  checks, approval to merge is implied.
- Within those bounds, the skills, agents and scripts here SHOULD encourage flow
  efficiency, security, codification and automation, so that the user makes
  decisions with low cognitive noise.

## G2. A person or the owner's safeguards decide what merges

The skills, agents and scripts here run in other people's repositories. The
owner of each repository is responsible for its checks: manual approval, or
their own safeguards around autonomy.

Here an agent is the non-deterministic part, including the skills and agents
that guide it, and logic is the deterministic part, such as a script.

- An agent or any logic in this repository MUST NOT approve a PR.
- An agent MUST NOT attempt to run fully autonomously.
- An agent MUST NOT bypass the owner's checks, or weaken or change them unless
  the user asks, and then only in a pull request.

An agent in this repository MAY set the `review` status, which is not an
approval.

A skill here MAY turn on auto-merge for a PR. That is within scope and safe, as
the repository's owner is required to put appropriate checks in place. Where the
owner requires none, the PR may merge at once. This repository gives
[guidance](docs/github-app.md) on how to set up approval, but it is not its
responsibility to enforce it.

## G3. Tests are isolated

A test here is an automated test, such as those that `make test` runs. Checks
that a user asks to run by hand are not tests. Tests run on every pull request,
and on our own machines with our own credentials, so they have to give the same
result wherever they run.

- A test MUST NOT call an external service, such as GitHub, a package registry
  or a model. It uses a stand-in instead.
- A test MUST NOT use the personal or system Git config of the machine it runs
  on. It sets what it needs itself.
- These cover whatever a test starts, such as a command or a child process.
- A CI job MAY download the dependencies that G4 pins, to set itself up.

## G4. Dependencies are pinned and listed in one place

A **dependency** is anything fetched from outside this repository to be
installed or run: packages, plugins, toolchains, installer scripts, downloaded
binaries, git clones, container images and CI actions. Dependencies have a cost,
so we keep them pinned and in one place, where we can see them.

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

### Where dependencies are listed

- Dependency lists MUST live in the manifests below. Scripts MUST read from a
  manifest and MUST NOT name packages or versions inline.
- A new manifest SHOULD NOT be added if an existing one can hold the entry.
- A new or renamed manifest MUST be added to this table in the same change.

| Manifest                                         | Lists                 |
| ------------------------------------------------ | --------------------- |
| [`.node-version`](.node-version)                 | Node.js version       |
| [`.python-version`](.python-version)             | Python version        |
| [`test/package.json`](test/package.json)         | Node packages, `pnpm` |
| [`test/pnpm-lock.yaml`](test/pnpm-lock.yaml)     | Node lockfile         |
| [`test/requirements.txt`](test/requirements.txt) | Python packages       |

CI actions are listed in the workflows that use them, in `.github/workflows/`.

### Exclusions

This guardrail doesn't apply to the cases listed here. If it's not listed, it's
not excluded.

- A change MUST NOT add an exclusion or widen one.
- A change that touches an excluded dependency SHOULD fix it.
- A change that fixes an exclusion MUST remove it from this list.

| Where                          | Loads                                |
| ------------------------------ | ------------------------------------ |
| `.github/workflows/build.yaml` | `ubuntu-latest` runner and its tools |

We expect these tools to be on a machine already, and they are the only ones
that don't count as dependencies here: `bash` and the POSIX utilities, `git`,
`gh`, `make` and `openssl`.

## G5. Checking is read-only

A check reports, so you can run it at any time without it changing anything.

- The `check` skill, and every script it runs, MUST NOT change any state: no
  file, Git ref, setting or anything on GitHub.

### Exemptions

`check` doesn't meet this guardrail yet. @ianhomer exempts these, as fixing them
is left to a later change. A change that fixes one MUST remove it from this
list.

| What `check` does                                       | How it ends                |
| ------------------------------------------------------- | -------------------------- |
| Runs `git fetch`, pruning in `check unfinished`         | It stops fetching          |
| Opens a pull request to fix or record a point, if asked | Fixing moves into `stream` |

## G6. A review runs none of the code and changes none of it

A review reads code that nobody may have seen, and judges it without touching
it.

- A review MUST NOT run a command from the repository or the pull request it
  reviews, such as its tests, lint or build, or load its code or config.
- A review MUST NOT change the repository's files, branches or settings, or the
  pull request's code or description.
- A review MAY run the scripts of the installed review skill, never the pull
  request's copy of them. It MAY also fetch, use a temporary worktree of its
  own, post its review and replies, comment, reopen threads, set the `review`
  status and log its steps.

## G7. The change, review and findings skills stand alone

You can cherry-pick one of these skills into your own installation, so each has
to work without the others.

- The `implement-change`, `review-pr` and `address-findings` skills MUST each
  work on its own, without either of the others installed or run.
- One of them MUST NOT reference another: not by name, by link or by using its
  files.
- What they share MUST be in a common folder that belongs to none of them, or in
  the Python package in `packages/stream`, which their scripts import.
  Cherry-picking one then takes its own folder, its agent definition if it has
  one, the common folder and `packages/stream`.

### Exemptions

These skills don't meet this guardrail yet. @ianhomer exempts what is listed, as
separating them is left to a later change. A change that fixes one MUST remove
it from this list.

| Skill              | What it references                                  | How it ends                 |
| ------------------ | --------------------------------------------------- | --------------------------- |
| `implement-change` | `review-pr` and its scripts, and `address-findings` | Shared parts move, links go |
| `review-pr`        | `implement-change`'s pages                          | Shared parts move, links go |
| `address-findings` | `implement-change`'s pages and scripts, `review-pr` | Shared parts move, links go |
