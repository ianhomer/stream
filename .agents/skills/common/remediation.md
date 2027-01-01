# Remediation

How a point from `check` is fixed or accepted. It only reports, so this is a
change of its own, made after the report.

When the user wants a point fixed, or says it's fine as it is, always open a PR.
It records that in the source of truth. A decision that's only in the
conversation is lost, and the next check raises the point again.

- To fix a point, change whatever makes the check raise it: the code or docs it
  found fault with, `GUARDRAILS.md`, or the `check` skill's own checks.
- To accept a point, change what it's judged by. An exemption doesn't, as it's
  for one PR alone.
  - **It breaks a guardrail or another guide:**
    [change the rule](exemptions.md#changing-the-rule-instead).
  - **It's a disagreement with a spec or decision:** change that.
  - **Anything else:** record
    [a rule of the repository's own](#a-repositorys-own-rule).
- A default branch that needs no check or approval to merge can't be accepted,
  wherever that's recorded. Say that only requiring one fixes it.
- To change one of the `check` skill's own checks for every repository, open the
  PR in the repository that holds these skills, and say so. If you can't open a
  PR where the source is, say so.
- Give each remediation its own PR. Only tiny ones may share one. One that needs
  a PR to itself never shares.
- Name the point IDs in the PR description, where it's
  [yours to change](pr-description.md#whose-you-may-change).
- A GitHub setting is still the user's to change. Say what to change.

## A repository's own rule

Record one only where the user asks, and end it only where they ask. It does one
of these, and counts only if it says both things:

- **Replaces a rule** in the check's `testing.md` or healthcheck, such as not
  requiring signed commits. It says which rule, and what the repository does
  instead.
- **Calls a point deliberate**, such as a security risk. It says what it covers,
  and that it's deliberate. It can't excuse a breach of a guardrail or another
  guide, or a disagreement with a spec or decision.

It also says who chose it and why. It covers only what it names, and counts only
[from the default branch](acceptance.md#accepting-a-change).

Where it goes depends on whether the repository
[keeps decision records](decisions.md#when-this-applies):

- **It does:** in an accepted decision record, unless its guidance says
  otherwise.
- **Everywhere else:** in the guide that covers it, or `AGENTS.md` if there's
  none. Link it in the PR's Handover, so that the reviewer can't miss it.

If the repository starts keeping records later, a rule already in a guide or
`AGENTS.md` still counts.
