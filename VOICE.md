# Voice

The tone of voice for everything written in this repository: docs, skills,
agents, code comments and the messages scripts print.

## V1. Succinct and relevant

Content MUST be succinct and relevant.

- Cut what the reader can do without, such as a preamble.
- Say each thing once. Elsewhere, link to it.

| Instead of                                       | Write                        |
| ------------------------------------------------ | ---------------------------- |
| Some context first. The skills are instructions… | The skills are instructions… |

## V2. Plain and direct

Use plain words. Start with the point, or with what to do.

- A sentence SHOULD hold one idea, in 25 words or fewer.
- A paragraph SHOULD hold one point, in three sentences or fewer.
- Lead with the rule. Put reasons and exceptions after it.
- Parallel items or conditions SHOULD be a list or table.

Instead of:

> An owner approves an exemption in their own agent session, or with a comment
> or review on the pull request, or by approving it, which covers what its
> description records at the time, so a later change needs a new approval.

Write:

> An owner can approve an exemption:
>
> - in their own agent session
> - by commenting on or reviewing the pull request
> - by approving it, if its description already records the exemption
>
> A later change needs a new approval.

## V3. Say why, briefly

Where a rule isn't obvious, give its reason in a clause: "Make each change in
its own worktree, so that we can work on several at once." Leave out reasons for
what is obvious.

## V4. You and we

Call the reader "you" and the project "we", except in a rule that names who it
binds, such as "An agent MUST NOT". You SHOULD use contractions, such as "don't"
and "isn't". Give instructions as commands, such as "Don't merge the PR".

## V5. Exact and honest

Name the actual command, file or setting, in code formatting where it can be
copied, such as `make lint`. Say what isn't tested, enforced or known, as in
"Nothing tests what the skills do yet".

## V6. Requirement words

Keep MUST, MUST NOT, SHOULD, SHOULD NOT and MAY, in capitals, for rules that a
change is judged by, as [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) and
[RFC 8174](https://www.rfc-editor.org/rfc/rfc8174) define them. Elsewhere, say
it plainly.

## V7. Messages say what to do

A message that reports a problem MUST say what is wrong. Where the reader can
fix it, it SHOULD also say how.

| Instead of           | Write                                                             |
| -------------------- | ----------------------------------------------------------------- |
| Dependency error.    | `rumdl not found. Run: make setup`                                |
| Installation failed. | `Not installed: run this from the main checkout, not a worktree.` |

## V8. British spelling and sentence case

Use British spelling, such as "behaviour" and "summarise", apart from names and
quoted text. Headings SHOULD be in sentence case: "Getting started", not
"Getting Started".
