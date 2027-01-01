# Exemptions

An exemption lets one pull request break a rule of a guide, such as a guardrail,
the voice or `TESTING.md`. Once merged, it's still a breach, so `check` raises
it until it's fixed or the rule is changed.

## Making one

- Make one only where the user asks.
  [Declining](acceptance.md#declined-findings) a finding that the PR breaks a
  guide is asking for one.
- If they gave no reason, ask for it, and for nothing else.
- Record it in the PR's description, never in a decision record or a guide. The
  Handover MUST start with an entry for each, so that the reviewer can't miss
  it:

  ```markdown
  ⚠️ **EXEMPTIONS** The rule, where it's broken, who asked for the exemption and why.
  ```

- It covers only what it names, in that PR alone.
- Until the entry is there, don't post a `**Declined:**` reply, and leave the
  finding open. Where the description isn't
  [yours to change](pr-description.md#whose-you-may-change), give the user the
  entry to add.

[Approving and merging](acceptance.md#accepting-a-change) the PR accepts it.

## Changing the rule instead

Anything meant to last changes the rule, and only where the user asks:

- **A guardrail:** add an exclusion under it, in a PR that changes only the
  guardrails.
- **Another guide:** add an exception beside the rule, which is then part of it.
- **A rule of the check's standard:** record
  [a rule of the repository's own](remediation.md#a-repositorys-own-rule).

It counts once it's on the default branch. A change that needs it waits for
that, or needs an exemption.
