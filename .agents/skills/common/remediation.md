# Remediation

How a point from `check` is fixed or accepted. It only reports, so this is a
change of its own, made after the report.

When the user wants a point fixed, or says it's fine as it is, always open a PR.
It records that in the source of truth. A decision that's only in the
conversation is lost, and the next check raises the point again.

- To fix a point, change whatever makes the check raise it: the code or docs it
  found fault with, `GUARDRAILS.md`, or the `check` skill's own checks.
- To accept a point, the user asks for an exemption from the rule in this
  repository, recorded as [Exemptions](pr-description.md#exemptions) says.
  Always record it [for good](pr-description.md#for-good), even if it isn't long
  standing or wide ranging. Don't loosen the guardrail itself, unless the user
  explicitly asks to change it. Approving and merging the PR
  [accepts it](acceptance.md#accepting-a-change).
- Where the user never means to follow a rule in `testing.md` or the healthcheck
  in this repository, record the repository's own rule there. Put it where an
  exemption from that rule [would go](pr-description.md#for-good): a decision
  record, the guide or `AGENTS.md`. It names:
  - which rule it replaces
  - what the repository does instead
  - who chose it and why

  If it goes in a guide or `AGENTS.md`, say so in the PR's Handover, with a
  link, so that the reviewer can't miss it. This also ends an exemption from
  that rule.
- A default branch that needs no check or approval to merge can't be accepted,
  wherever that's recorded. Say that only requiring one fixes it.
- To change one of the `check` skill's own checks for every repository, open the
  PR in the repository that holds these skills, and say so. If you can't open a
  PR where the source is, say so.
- Give each remediation its own PR. Only tiny ones may share one. One that needs
  a PR to itself, as a guardrail exemption does, never shares.
- Name the point IDs in the PR description, where it's
  [yours to change](pr-description.md#whose-you-may-change).
- A GitHub setting is still the user's to change. Say what to change.
