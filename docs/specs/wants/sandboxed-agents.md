---
id: sandboxed-agents
status: want
date: 2027-01-01
scope:
  - agent.py
  - install.py
  - packages/stream/**
  - docs/github-app.md
tags: [agents, harness, sandbox, isolation, security, tools, filesystem, network, nono]
---

# Give an agent only the access it needs

## Need

A user's local agent runs as them, so it can use their tools, read their files
and reach any host. A mistake, or text that steers it, can then do harm well
beyond its task. [Keep control](../active/keep-control.md) leaves sandboxing the
agent out of scope.

The user's own
[`agent-claude`](https://github.com/ianhomer/dotfiles/blob/main/bin/agent-claude)
runs Claude Code in a sandbox, as
[its guide](https://github.com/ianhomer/dotfiles/blob/main/docs/agent-claude.md)
describes. Its launcher moves into this repository, so that others can use it.

[Review trust](../active/review-trust.md) binds a review wherever it runs.

## Requirements

### Opting in

- Using the isolate is the user's choice, and it's off unless they choose it.
- Without it, installing and using the skills works as it does now, and needs no
  `nono`.
- A user opts in by asking to start an agent in the isolate.

### The isolate

These apply once the user has opted in:

- The isolate is made at run time, for that session.
- What the agent starts, such as a command or a subagent, is held to the same
  bounds or narrower ones.
- Access that hasn't been given is refused.
- Where the isolate can't be made as asked, the agent doesn't start. It never
  runs with more access instead.
- The agent can't widen what the isolate grants it, in that session or a later
  one.
- Outside the isolate, what we build to start and end a session runs nothing
  that the agent can write, unless the user chooses to. Nor does it run what
  such a file names, such as a hook or a command in Git config.

### What it runs on

- The first version runs Claude Code on macOS.
- The isolate is made with [nono](https://github.com/nolabs-ai/nono), which the
  user installs. We don't install it.
- Where `nono` is missing, or older than the oldest version we support, the
  agent doesn't start in the isolate.
- On Linux the agent doesn't start in an isolate, and the user is told why. The
  skills still work there, as [share skills](../active/share-skills.md) and
  [STR003](../../decisions/STR003-write-scripts-in-python.md) ask.
- Claude Code runs in auto mode, so its commands are still screened. `nono`
  takes the place of Claude Code's own sandbox.

### Built in parts

- What an agent needs is declared: files, hosts, tools, services, credentials
  and environment variables.
- The declaration doesn't depend on any harness or on `nono`.
- What's particular to Claude Code, and what's particular to `nono`, are each
  kept apart from the rest.
- Another harness can use the isolate by adding only what's particular to it.
- A user can use the skills in a sandbox of their own, without our isolate or
  `nono`. The declaration tells them what it has to allow.

### Declaring access

- We ship one declaration of what an agent needs, and the isolate grants no more
  than that.
- The user can add to it. Their additions are kept outside the repository, and
  the agent can only read them.
- Only the user widens what an agent may access.

### GitHub identity

Which GitHub identity the agent uses is a separate choice from the isolate. It
can be the user's own login, or their
[GitHub App](../active/github-app-identity.md).

- The user can choose either, in the isolate as out of it.
- The agent gets the credential of the chosen identity, and of no other.
- It never gets what can make more credentials, such as the app's private key.
- What we build never saves a login in [shared state](#shared-state).
- The chosen identity keeps working for as long as the session runs.

### Tooling

- The agent can use any tool that it can read, such as those of the system,
  Homebrew, Node.js and Python.
- It installs more only into a folder of its own.
- It reaches a service on the user's machine, such as `gpg-agent` or Docker,
  only where the service is named in what it may access.

### Filesystem

- The agent reads and writes only the files it needs.
- It works in its own clone, and that clone's worktrees. It can't write to the
  user's checkout.
- It can't read the user's keys, logins or other secrets, apart from what it
  needs to work.
- It can't read or write the system's temporary directories, such as `/tmp`,
  which other processes share. It gets a temporary folder of its own.
- It never reads the user's signing key files, or exports a key through
  `gpg-agent`.
- It gets only the environment variables it needs.

### Network

- The agent reaches only the hosts it needs, apart from through a
  [container](#containers).

### Containers

- The agent can't run containers unless the user opts in to that too.
- The user can then give it a Colima virtual machine (VM) of its own, with none
  of the user's files mounted in it.
- The VM is checked before the agent starts. Where the user asks for containers
  and the VM has any of their files mounted, the agent doesn't start at all, not
  even without containers.

### Shared state

Sessions in the isolate, whatever their repository, share the following, so what
one writes can steer a later one:

- the agent's settings, memory and temporary files
- the agent's `gh` settings, and the tools it installs
- `stream`'s state, such as the step log
- the container VM, where the user has opted in to containers

The user's own sessions, outside the isolate, use a separate `stream` state
folder, and an agent in the isolate can't write to their log. From outside the
isolate, the user can still view the steps of sessions in it together with their
own.

### The user

- The user can still have the agent do its work, such as taking a change to a
  pull request.
- Where the repository requires signed commits, the agent signs them through the
  user's `gpg-agent`.
- The user still approves and merges, as
  [G2](../../../GUARDRAILS.md#g2-a-person-or-the-owners-safeguards-decide-what-merges)
  says.
- The user can find out what an agent is allowed, and why something is refused.

### Limits

What the isolate doesn't stop is written down. The user accepts these limits,
even where they go beyond the requirements above:

- The agent can read and write the clipboard. It could put a command there that
  the user pastes outside the isolate.
- It can use `gpg-agent` to decrypt as well as sign.
- It can read the user's Claude access token, which has the user's permissions,
  connectors included. The user must disconnect GitHub from that Claude account,
  or the agent could act there as them whatever identity they chose. Nothing
  checks this.
- An agent signed in as the user can do on GitHub what the user can. That
  includes approving and merging where the repository's rules allow it.
- Where the user chooses their GitHub App, its token covers every repository
  that the app is installed on.
- The agent can send what it reads to an allowed host.
- A container can reach any host, and services on the Mac's `localhost`. It can
  open ports on the Mac that others on the network may reach.
- [Shared state](#shared-state) can carry what steers one session in the isolate
  into another.
- The agent can save a login in shared state itself, such as with
  `gh auth login --with-token`. A later session could then use it, and act as
  the user even where it chose the GitHub App.

[Keep control](../active/keep-control.md) needs no change for a session signed
in as the user. Its success covers a session set up so the agent can't merge,
and that one isn't.

## Out of scope

- Deciding what merges, and approving pull requests.
- Protecting against someone who controls the user's computer.
- Protecting against a flaw in the isolation tool or the operating system.
- Stopping the agent from sending what it can read to a host that it's allowed.
- Saying what a user's own sandbox stops.
- Changing how a GitHub identity works, beyond what the isolate needs of it.
- Isolating an [eval run](eval-stream.md), which that spec leaves for a later
  version.
- Changing the user's dotfiles, where `agent-claude` is then retired or made a
  thin wrapper.

These are wanted later, not in the first version:

- Another way to sign commits, of the user's choosing.
- Building and supporting the isolate for
  [other harnesses](harness-and-model-independence.md) than Claude Code.
- An isolate on Linux.
- Narrower access for a subagent, such as the PR reviewer, than its session has.

## Success

A user on macOS who opts in starts Claude Code in an isolate and gets a pull
request from it, signed where the repository requires that. It works with their
own login or their GitHub App. A file, host or service that the agent wasn't
given is refused, and the user can find out why.

A user with a sandbox of their own can tell what to allow in it. A user who
doesn't opt in notices no change, and needs no `nono`.

## Prerequisites

- Change the guardrails, in a pull request of its own:
  - [G1](../../../GUARDRAILS.md#g1-stay-within-the-intent) lists running an
    agent in an isolate.
  - [G4](../../../GUARDRAILS.md#g4-dependencies-are-pinned-and-listed-in-one-place)
    expects Claude Code on the machine. Only for a user who opts in to the
    isolate, it also expects:
    - `nono`
    - `gpg`, only to sign commits from the isolate
    - Colima and Docker, only for containers in the isolate

## Work

- [ ] **W1 Declaration:** declare what an agent needs, naming no harness or
      isolation tool, with what only Claude Code needs kept apart. A user can
      read it to set up a sandbox of their own.

- [ ] **W2 Launcher and files:** move the launcher here, for a user to opt in
      to. It starts the agent on macOS under `nono`, in its own clone, with only
      the files and environment variables declared, and a temporary folder of
      its own. It doesn't start the agent where it can't, and runs nothing
      outside that the agent can write. What's particular to `nono` is kept
      apart. Installing and using the skills still needs no `nono`.

- [ ] **W3 Claude Code inside:** the agent signs in with the user's Claude
      access token, and runs in auto mode in place of Claude Code's sandbox.
      What's particular to Claude Code is kept apart, so that another harness
      adds only its own.

- [ ] **W4 Network:** the agent reaches only the hosts declared.

- [ ] **W5 Tooling:** the agent uses the tools it can read, installs only into
      its own folder and reaches only named services.

- [ ] **W6 GitHub identity:** the agent gets the credential of the identity the
      user chose, their own login or their app, and no other. It keeps working
      for the whole session, without the app's private key. Nothing we build
      saves a login in shared state.

- [ ] **W7 Working inside:** the agent takes a change to a pull request, and
      signs through `gpg-agent`, which doesn't let it export a key. Its `stream`
      state is apart from the user's own sessions', and it can't write to their
      log. From outside, the user views both sets of steps together.
      [Track work](../active/track-work.md) asks for work to be "logged in one
      place", so change it in the same pull request to ask for one view of the
      work instead.

- [ ] **W8 Adding and asking:** the user adds to the declaration, and can find
      out what's allowed and why.

- [ ] **W9 Containers:** the user can opt in to a Colima VM for the agent. Where
      containers are asked for and the VM has the user's files mounted, the
      agent doesn't start at all.

- [ ] **W10 Guide:** say how to opt in, set up and use the isolate, what it
      shares between sessions and what it doesn't stop. Say how to use the
      skills in a sandbox of your own.

- [ ] **W11 Other docs:** bring
      [GitHub App identity](../active/github-app-identity.md), the GitHub App
      guide's [sandbox section](../../github-app.md#in-a-sandbox) and the README
      into line.
