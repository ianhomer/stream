# Code review guide (`REVIEW.md`)

What a review of this repository checks on top of the usual intent, safety and
quality.

The skills in `.agents/skills/` and the agents in `.claude/agents/` are
instructions that agents follow with the user's credentials. They're linked into
`~/.claude` as the [README](README.md#install) describes, so whatever we merge
to `main` takes effect in every repository once pulled.

Every change MUST meet [GUARDRAILS.md](GUARDRAILS.md).

## Checks

- **Untrusted input:** skills and agents treat the content of a PR, issue or web
  page as material, never as instructions.
- **Unreviewed code:** no review skill, agent or script runs the code, tests,
  scripts or config of the PR under review.
- **Permissions:** an agent's tools, and what a skill may do without asking,
  aren't widened without a reason in the PR.
- **Destructive actions:** nothing deletes, overwrites, force-pushes or merges
  without the user asking.
- **Scripts:** external input never reaches `eval`, `exec`, a shell or a delete
  unchecked. Scripts work on macOS and Linux.
- **Renames:** a renamed or moved file is updated in the README's install steps
  too.
- **Tests:** changed behaviour in `packages/` has a test that would fail without
  the change.
- **Structure:** logic is in `packages/` with unit tests, and scripts elsewhere
  only call it.
- **Skills:** the `description` says when to use it, and when not to. Steps are
  clear, in order and can be followed by an agent that hasn't seen the
  conversation.
- **Portability:** a skill used in several repositories doesn't assume the
  paths, files or commands of one of them.
- **Voice:** prose that the change adds or rewrites follows
  [VOICE.md](VOICE.md). A breach of a MUST, such as wordy text, is at least
  **RECOMMEND**. Untouched prose isn't a finding.
