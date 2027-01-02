# Guardrails (`GUARDRAILS.md`)

These are the safety boundaries for this repository. They apply to every change,
whether a person or an agent makes it. We apply them when writing a change
([AGENTS.md](AGENTS.md)) and again when reviewing one ([REVIEW.md](REVIEW.md)).

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are used as defined in
[RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) and
[RFC 8174](https://www.rfc-editor.org/rfc/rfc8174).

## Changes and exemptions

A breach of a guardrail has three ways out: fix it, exempt it for one pull
request, or change the guardrail.

- This file MUST only be changed in a pull request that does nothing else, and
  whose title says that it changes the guardrails. The only exceptions go in the
  change that causes them:
  - an update that G4 asks for, to its manifest table
  - removing an exclusion that the change fixes
- A **user** is whoever an agent is working for.
- A pull request's approval, and then the explicit action to merge it, accept
  everything in it, exemptions included.
- A comment, or a review that doesn't approve, MUST NOT count as accepting
  anything in a pull request.
- An agent MUST NOT make an exemption, or add or widen an exclusion, unless the
  user asks for it.
- An exemption covers only what it names, in that pull request alone.
- An exemption MUST be recorded in a prominent section of the pull request's
  description, saying which rule it's from, who asked for it and why. A decision
  record MUST NOT be used.
- A review MAY pass an exemption that the pull request records, before it's
  approved.
- Anything meant to last MUST be an exclusion instead. That changes the
  guardrail, and is listed under it.

---

## G1. Stay within the intent

**Purpose:** a flow for making safe changes that the user governs.

**Scope:** skills, agents and scripts for agentic development, to use in your
own repositories. They help:

- agree what to build, and build to it
- record the decisions that guide later changes, and keep to them
- make a change on its own branch and pull request
- review it
- address the findings
- check how a repository is set up
- let an agent act on GitHub as an app
- run an agent in an isolate, with only the access it needs, if the user opts in

They're parts to use or cherry-pick, and aim not to tie you to one agent harness
or model.

What may merge, and how much autonomy an agent has, is for each repository's
owner to decide.

- A change MUST NOT take this repository beyond that purpose and scope.
- An agent MUST NOT go beyond what the user has approved, whether in setting
  guardrails, the scope of the repository or a change to it. The skills, agents
  and scripts here MUST hold to the same bounds.
- Asking for a change approves committing and pushing it and opening its pull
  request. It doesn't approve merging it. The repository's rules decide what may
  merge.
- Within those bounds, the skills, agents and scripts here SHOULD encourage the
  following, so that the user makes decisions with low cognitive noise:
  - flow efficiency
  - security
  - codification
  - automation

## G2. A person or the owner's safeguards decide what merges

The skills, agents and scripts here run in other people's repositories. The
owner of each repository is responsible for its checks: manual approval, or
their own safeguards around autonomy.

Here an agent is the non-deterministic part, including the skills and agents
that guide it. Logic is the deterministic part, such as a script.

- An agent or any logic in this repository MUST NOT approve a PR.
- An agent MUST NOT attempt to run fully autonomously.
- An agent MUST NOT bypass the owner's checks, or weaken or change them unless
  the user asks, and then only in a pull request.

An agent in this repository MAY set the `review` status, which isn't an
approval.

A skill, agent or script here MUST NOT turn on auto-merge for a PR or merge one.
The user does one or the other on each PR.

We give [guidance](docs/github-app.md) on how to set up approval, but it isn't
our responsibility to enforce it.

## G3. Tests are isolated

A test here is an automated test, such as those that `make test` runs. Checks
that a user asks to run by hand aren't tests.

Tests run on every pull request, and on our own machines with our own
credentials. So they have to give the same result wherever they run.

- A test MUST NOT call an external service, such as GitHub, a package registry
  or a model. It uses a stand-in instead.
- A test MUST NOT use the personal or system Git config of the machine it runs
  on. It sets what it needs itself.
- These cover whatever a test starts, such as a command or a child process.
- A CI job MAY download the dependencies that G4 pins, to set itself up.

## G4. Dependencies are pinned and listed in one place

A **dependency** is anything fetched from outside this repository to be
installed or run. That includes packages, plugins, toolchains, installer
scripts, downloaded binaries, git clones, container images and CI actions.
Dependencies have a cost, so we keep them pinned and in one place, where we can
see them.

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

| Manifest                                         | Lists           |
| ------------------------------------------------ | --------------- |
| [`.python-version`](.python-version)             | Python version  |
| [`.python-version-min`](.python-version-min)     | Oldest Python   |
| [`.nono-version-min`](.nono-version-min)         | Oldest `nono`   |
| [`test/requirements.txt`](test/requirements.txt) | Python packages |

CI actions are listed in the workflows that use them, in `.github/workflows/`.

### Exclusions

This guardrail doesn't apply to the cases listed here. If it's not listed, it's
not excluded.

- A change that touches an excluded dependency SHOULD fix it.
- A change that fixes an exclusion MUST remove it from this list.

| Where                          | Loads                                |
| ------------------------------ | ------------------------------------ |
| `.github/workflows/build.yaml` | `ubuntu-latest` runner and its tools |

We expect these tools to be on a machine already. They're the only ones that
don't count as dependencies here:

- `bash` and the POSIX utilities, `git`, `gh`, `make` and `openssl`
- `python3`, at the version in [`.python-version-min`](.python-version-min) or
  later, as [STR003](docs/decisions/STR003-write-scripts-in-python.md) says. A
  Python that CI installs is still a dependency.
- Claude Code
- only for a user who opts in to the isolate that
  [G1](#g1-stay-within-the-intent) lists:
  - `nono`. Installing and using the skills needs no `nono`.
  - `gpg`, only to sign commits from the isolate
  - `colima` and `docker`, only for containers in the isolate
  - macOS's `security`, only to read the user's Claude access token when
    starting an agent. Only logic, as
    [G2](#g2-a-person-or-the-owners-safeguards-decide-what-merges) defines it,
    MAY use it, and only outside the isolate. An agent MUST NOT run it, and the
    isolate MUST deny it to the agent.

## G5. Checking is read-only

A check reports, so you can run it at any time without it changing your work.

- The `check` skill, and every script it runs, MUST NOT change any state: no
  file, Git ref, setting or anything on GitHub. The only exceptions are that a
  check MAY:
  - cache the app's sign-in token
  - fetch from `origin`, so that it judges the latest default branch. This may
    update only remote-tracking refs and add the Git objects behind them, never
    local branches or working files.

## G6. A review runs none of the code and changes none of it

A review reads code that nobody may have seen, and judges it without touching
it.

- A review MUST NOT do either of these to the repository or the pull request it
  reviews:
  - run a command from it, such as its tests, lint or build
  - load its code or config
- A review MUST NOT change the repository's files, branches or settings, or the
  pull request's code or description.
- A review MAY run the scripts of the installed review skill, never the pull
  request's copy of them. It MAY also:
  - fetch
  - use a temporary worktree of its own
  - post its review and replies
  - comment
  - reopen threads
  - set the `review` status
  - log its steps

## G7. The change, review and findings skills stand alone

You can cherry-pick one of these skills into your own installation, so each has
to work without the others.

- The `implement-change`, `review-pr` and `address-findings` skills MUST each
  work on its own, without either of the others installed or run.
- One of them MUST NOT reference another: not by name, by link or by using its
  files.
- What they share MUST be in one of these:
  - a common folder that belongs to none of them
  - the Python package in `packages/stream`, which their scripts import

  Cherry-picking one then takes its own folder, its agent definition if it has
  one, the common folder and `packages/stream`.

## G8. Manual mode takes one operation at a time

You use `manual` mode, installed with `./install.py --mode manual`, to control
each step yourself. This guardrail binds the skills and agents that it installs,
and the scripts they run for these operations. It doesn't cover installing or
setting up the GitHub App.

- They MUST only do these operations:
  - a check, which has no side effects and writes nothing, except that it may
    fetch from `origin`, as G5 allows, and cache the app's token
  - implementing a change
  - fixing findings
  - reviewing a PR, sharing the findings only in the local session
  - backfilling specs, which only reads, except that it may fetch and cache the
    app's token. It proposes specs and sets out a change for each that the user
    chooses. It changes no other file, opens no PR and runs no other skill
- They MUST NOT hand over from one of these operations to another. For example,
  fixing findings MUST NOT start a review, and a review MUST NOT start fixing
  its findings.
- They MUST NOT post a review to a PR.

This guards normal use, and isn't a security barrier. Once manual mode is saved,
`pr.py` refuses `review`, `underway` and `result`, but `comment` and `reply`
work, as fixing findings needs them. It doesn't stop an agent that sets out to
get round it, such as by calling `gh`, editing the config or running
`./install.py --mode stream`.
