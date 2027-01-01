---
id: sandboxed-agents
status: want
date: 2027-01-01
scope:
  - agent.py
  - install.py
  - packages/stream/**
  - docs/github-app.md
tags: [agents, sandbox, isolation, security, tools, filesystem, network, nono]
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

The [GitHub App identity](../active/github-app-identity.md) already works in a
sandbox, but without the app's private key it works
[only until the token ages out](../../github-app.md#in-a-sandbox). Keeping it
working needs building. [Review trust](../active/review-trust.md) binds a review
wherever it runs.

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

### Declaring access

- We ship one profile of the files, hosts, tools and services that an agent may
  access.
- The user can add to it. Their additions are kept outside the repository, and
  the agent can only read them.
- Only the user widens what an agent may access.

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
- It never reads the GitHub App's private key or the user's signing key files.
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
- `stream`'s state, such as the step log
- the container VM, where the user has opted in to containers

The user's own sessions, outside the isolate, use a separate `stream` state
folder, and an agent in the isolate can't write to their log. From outside the
isolate, the user can still view the steps of sessions in it together with their
own.

### The user

- The user can still have the agent do its work, such as taking a change to a
  pull request.
- That work can go out as the user's GitHub App, for as long as the session
  runs.
- Where the repository requires signed commits, the agent signs them through the
  user's `gpg-agent`.
- Claude Code runs in auto mode, so its commands are still screened. `nono`
  takes the place of Claude Code's own sandbox.
- The user still approves and merges, as
  [G2](../../../GUARDRAILS.md#g2-a-person-or-the-owners-safeguards-decide-what-merges)
  says.
- The user can find out what an agent is allowed, and why something is refused.

### Limits

What the isolate doesn't stop is written down. The user accepts these limits,
even where they go beyond the requirements above:

- The agent can read the clipboard.
- It can use `gpg-agent` to decrypt as well as sign.
- It can read the user's Claude access token, which has the user's permissions,
  connectors included. The user must disconnect GitHub from that Claude account,
  which nothing checks.
- The GitHub App's token covers every repository that the app is installed on.
- The agent can send what it reads to an allowed host.
- A container can reach any host.
- [Shared state](#shared-state) can carry what steers one session in the isolate
  into another.

## Out of scope

- Deciding what merges, and approving pull requests.
- Protecting against someone who controls the user's computer.
- Protecting against a flaw in the isolation tool or the operating system.
- Stopping the agent from sending what it can read to a host that it's allowed.
- Isolating an [eval run](eval-stream.md), which that spec leaves for a later
  version.
- Changing the user's dotfiles, where `agent-claude` is then retired or made a
  thin wrapper.

These are wanted later, not in the first version:

- Another way to sign commits, of the user's choosing.
- [Other harnesses](harness-and-model-independence.md) than Claude Code.
- An isolate on Linux.
- Narrower access for a subagent, such as the PR reviewer, than its session has.

## Success

A user on macOS who opts in starts Claude Code in an isolate and gets a signed
pull request from it, as their GitHub App. A file, host or service that the
agent wasn't given is refused, and the user can find out why. A user who doesn't
opt in notices no change, and needs no `nono`.

## Prerequisites

- Change the guardrails, in a pull request of its own:
  - [G1](../../../GUARDRAILS.md#g1-stay-within-the-intent) lists running an
    agent in an isolate.
  - [G4](../../../GUARDRAILS.md#g4-dependencies-are-pinned-and-listed-in-one-place)
    expects `nono` on the machine, only for a user who opts in to the isolate.

## Work

- [ ] **W1 Launcher and files:** move the launcher here, for a user to opt in
      to. It starts the agent on macOS under `nono`, in its own clone, with only
      the files and environment variables it needs, and a temporary folder of
      its own. It doesn't start the agent where it can't, and runs nothing
      outside that the agent can write. Installing and using the skills still
      needs no `nono`.

- [ ] **W2 Claude Code inside:** the agent signs in with the user's Claude
      access token, and runs in auto mode in place of Claude Code's sandbox.

- [ ] **W3 Network:** the agent reaches only the hosts it needs.

- [ ] **W4 Tooling:** the agent uses the tools it can read, installs only into
      its own folder and reaches only named services.

- [ ] **W5 Working inside:** the agent takes a change to a pull request as the
      GitHub App, kept signed in without the app's key. It signs through
      `gpg-agent`. Its `stream` state is apart from the user's own sessions',
      and it can't write to their log. From outside, the user views both sets of
      steps together. [Track work](../active/track-work.md) asks for work to be
      "logged in one place", so change it in the same pull request to ask for
      one view of the work instead.

- [ ] **W6 Declaring and asking:** the user adds to the shipped profile, and can
      find out what's allowed and why.

- [ ] **W7 Containers:** the user can opt in to a Colima VM for the agent. Where
      containers are asked for and the VM has the user's files mounted, the
      agent doesn't start at all.

- [ ] **W8 Guide:** say how to opt in, set up and use the isolate, what it
      shares between sessions and what it doesn't stop.

- [ ] **W9 Other docs:** bring [keep control](../active/keep-control.md),
      [GitHub App identity](../active/github-app-identity.md), the GitHub App
      guide's [sandbox section](../../github-app.md#in-a-sandbox) and the README
      into line.
