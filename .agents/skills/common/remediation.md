# Remediation

How a point from `check` is fixed or accepted. It only reports, so this is a
change of its own, made after the report.

When the user asks for a point to be fixed, or says it is fine as it is, always
open a PR that records that in the source of truth. A decision that is only in
the conversation is lost, and the next check raises the point again.

- To fix a point, change whatever makes the check raise it: the code or docs it
  found fault with, `GUARDRAILS.md`, or the `check` skill's own checks.
- To accept a point, an [owner](owners.md) makes an exemption from the rule in
  this repository. Record who made it, why, and how it will end: what it covers
  is fixed later, or the rule is changed. If they didn't say which, ask. One
  from a guardrail is listed in `GUARDRAILS.md`, under that guardrail, in a PR
  that does nothing else, and never in a decision record. Where a change needs
  it, that PR merges first, as [PR description](pr-description.md) says. One
  from another guide goes in a decision record, marked accepted, as an owner
  made it. If `AGENTS.md` doesn't say where decision records are, add that in
  the same PR. Don't loosen the guardrail itself, unless an owner explicitly
  asks to change it.
- Where an owner never means to follow a rule in `testing.md` or the healthcheck
  in this repository, record that in an accepted decision record there: which
  rule it replaces, what the repository does instead, who chose it and why. As
  for an exemption, `AGENTS.md` must say where decision records are. This also
  ends an exemption from that rule.
- A default branch that needs no check or approval to merge can't be accepted in
  a record. Say that only requiring one fixes it.
- Where the user wants to change one of the `check` skill's own checks for every
  repository, open the PR in the repository that holds these skills, and say so.
  If you can't open a PR where the source is, say so.
- Give each remediation its own PR. Only tiny ones may share one. One that needs
  a PR to itself, as a guardrail exemption does, never shares.
- Name the point IDs in the PR description, where it is
  [yours to change](pr-description.md#whose-you-may-change).
- A GitHub setting is still the user's to change. Say what to change.
