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

[`agent-claude`](https://github.com/ianhomer/dotfiles/blob/main/bin/agent-claude)
shows the approach to start from, and
[its guide](https://github.com/ianhomer/dotfiles/blob/main/docs/agent-claude.md)
lists its limits.

The [GitHub App identity](../active/github-app-identity.md) already works in a
sandbox, but without the app's private key it works
[only until the token ages out](../../github-app.md#in-a-sandbox). Keeping it
working needs building. [Review trust](../active/review-trust.md) binds a review
wherever it runs.

## Requirements

### The isolate

- The user can start an agent in an isolate, made at run time for that session.
- What the agent starts, such as a command or a subagent, is held to the same
  bounds or narrower ones.
- Access that hasn't been given is refused.
- Where the isolate can't be made as asked, the agent doesn't start. It never
  runs with more access instead.
- The agent can't widen its own access, in that session or a later one.
- Outside the isolate, what we build to start and end a session runs nothing
  that the agent can write, unless the user chooses to. Nor does it run what
  such a file names, such as a hook or a command in Git config.

### Tooling

- The agent has only the tools it needs.
- A service on the user's machine is a tool like any other, such as a key agent
  or a container engine. The agent reaches only those it needs.

### Filesystem

- The agent reads and writes only the files it needs.
- It can't write to the user's checkout.
- It can't read the user's keys, logins or other secrets, apart from what it
  needs to work. What it needs never includes the GitHub App's private key or
  the user's signing keys.
- It gets only the environment variables it needs.

### Network

- The agent reaches only the hosts it needs.

### The user

- The user can still have the agent do its work, such as taking a change to a
  pull request.
- That work can go out as the user's GitHub App, with commits signed where the
  repository requires it.
- The user can find out what an agent is allowed, and why something is refused.
- What the isolate doesn't stop is written down.

## Out of scope

- Deciding what merges, and approving pull requests.
- Protecting against someone who controls the user's computer.
- Protecting against a flaw in the isolation tool or the operating system.
- Stopping the agent from sending what it can read to a host that it's allowed.
- Isolating an [eval run](eval-stream.md), which that spec leaves for a later
  version.

## Success

A user starts an agent in an isolate and gets a pull request from it. A tool,
file or host that the agent wasn't given is refused, and the user can find out
why.

## Prerequisites

- Confirm [nono](https://github.com/nolabs-ai/nono) as the isolation tool. It's
  the likely choice.
- Does this live here, or stay in the user's dotfiles? If here, what happens to
  `agent-claude`?
- If it lives here, [G1](../../../GUARDRAILS.md#g1-stay-within-the-intent)
  doesn't list running an agent in an isolate. It needs adding, in a pull
  request of its own.
- [G4](../../../GUARDRAILS.md#g4-dependencies-are-pinned-and-listed-in-one-place)
  asks for each dependency to be pinned and listed. Do we install a pinned
  version of the isolation tool, or expect it on the machine? The latter needs
  the guardrail changed.
- Is it Claude Code only at first, or
  [any harness](harness-and-model-independence.md)?
- Which platforms does it have to work on: macOS, Linux or both?
  [Share skills](../active/share-skills.md) asks both of the skills.
- How is what an agent needs declared, such as by repository or by task? Who can
  widen it?
- How narrow is tooling: only the tools named, or any system tool it can read?
  May the agent install more?
- Does a subagent, such as the reviewer, need narrower access than its session?
- Are containers in scope? In `agent-claude`, a container runs outside the
  isolate and can reach any host.
- What may sessions and repositories share? In `agent-claude`, the agent's
  settings, memory, temporary files, container VM and `stream` state are shared.
- Does the isolate replace the harness's own permission prompts and sandbox?
  `agent-claude` turns both off and runs in auto mode.
  [G2](../../../GUARDRAILS.md#g2-a-person-or-the-owners-safeguards-decide-what-merges)
  says an agent MUST NOT attempt to run fully autonomously.
- Which of the limits in
  [`agent-claude`'s guide](https://github.com/ianhomer/dotfiles/blob/main/docs/agent-claude.md)
  are acceptable? Go through each, including these:
  - The agent can read the clipboard.
  - It can decrypt with the user's `gpg-agent`.
  - It can read the user's Claude access token, which has the user's
    permissions, connectors included. Where that account is connected to GitHub,
    a connector could act there as the user, against
    [keep control](../active/keep-control.md)'s bar on merging without approval.
  - A GitHub App token covers every repository the app is installed on.
- Confirm that the work below is right.

## Work

- [ ] **W1 Filesystem isolate:** a script starts an agent with only the files
      and environment variables it needs, and doesn't start it otherwise.
      Outside the isolate, it runs nothing that the agent can write.

- [ ] **W2 Network:** the agent reaches only the hosts it needs.

- [ ] **W3 Tooling:** the agent has only the tools and services it needs.

- [ ] **W4 Working inside:** the agent takes a change to a signed pull request
      as the GitHub App, without reading the app's key.

- [ ] **W5 Declaring and asking:** what an agent needs is declared, and the user
      can find out what's allowed and why.

- [ ] **W6 Limits:** a guide says how to use the isolate and what it doesn't
      stop.
