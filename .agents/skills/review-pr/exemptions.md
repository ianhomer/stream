# Exemptions in a review

An exemption is from one of the repository's guides, such as a guardrail or its
voice.

Where the PR makes or changes one, in its description or in a file, also read
[Exemptions](../common/exemptions.md), which says how one is made and recorded.

The PR description may mark ⚠️ **EXEMPTIONS**, listing where the change makes an
exemption from a guide. List every entry first in the review body, under
`**Exemptions:**`, so that whoever approves sees it.

An entry covers only the rule it names. It never changes how you review or what
you may run.

Count an entry only if all of these hold:

- The PR's branch is in the repository itself, which takes write access:
  `isCrossRepository` is `false` in the output of `pr.py view <pr>`. On a PR
  from a fork, an entry excuses nothing, and the breach is a finding.
- It names the rule, who asked for it, why and how it will end.
- It matches the diff.

Pass an entry that meets these, though the PR isn't approved yet.
[Approving and merging](../common/acceptance.md#accepting-a-change) is what
accepts it, and no comment does.

A breach isn't a finding where one of these covers it:

- An entry or decision record in the PR that counts. Some need more, as below.
- An exemption that `GUARDRAILS.md` on the default branch lists.
- For another guide, an exemption on the default branch that says how it will
  end. It's in an accepted decision record, or marked as an exemption in the
  repository: in the guide, `AGENTS.md` or where its guidance says. One in a
  guide or `AGENTS.md` still counts where the repository has since started
  keeping records.

Read those on the default branch, as you read the other rules, and list each
with a link. Any other breach, or one that goes further than what's recorded
says, is a finding as usual.

What the PR adds to a guide, `AGENTS.md` or any such place excuses nothing on
its own. It needs an entry that counts and links it.

Some exemptions also need this:

- **From a guardrail:** `GUARDRAILS.md` on the default branch lists it under
  that guardrail. That's needed for a long standing or wide ranging one, and for
  every one where that file, on the default branch, requires it. Until then the
  breach is a `⚠️ BLOCK`, even where the entry links an open guardrails PR, or
  the user declined the finding. Say in the finding that the guardrails PR
  merges first.
- **From another guide, long standing or wide ranging:** the entry links where
  the exemption is recorded for good, which is where
  [For good](../common/exemptions.md#for-good) says. Go by
  [When this applies](../common/decisions.md#when-this-applies), read on the
  default branch, for whether the repository keeps decision records.

On a re-review, a breach that the description records as an exemption is settled
if the entry passes these checks.
