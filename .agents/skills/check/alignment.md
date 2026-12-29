# Alignment

Check that the guardrails, specs, decisions and implementation agree, and that
every gap between them is explicit.

## Sources

Find each where `AGENTS.md` says it is:

- **Guardrails:** `GUARDRAILS.md`, or the file `AGENTS.md` names.
- **Specs:** what the repository wants. Compare only those that bind, as the
  repository's guide to specs says. Without a guide, a spec binds unless it says
  it isn't agreed.
- **Decisions:** the records that bind, which the [Rules](SKILL.md#rules) say
  how to find.
- **Implementation:** the other tracked files (`git ls-files`), including code,
  config, CI, skills, agents and guides.

Say which of the first three the repository doesn't have, and compare the rest.
If it has none of them, report `NOT CHECKED`.

## Compare

Read every guardrail, and every spec and decision that binds, in full. Compare
each with the implementation and with each other. Look for:

- **Conflict:** two of them say different things.
- **Unmet:** a guardrail, requirement or decision that the implementation
  doesn't meet, or only partly meets.
- **Unrecorded:** behaviour or a choice that matters, with no spec or decision
  behind it, or beyond what they or the guardrails allow.
- **Missing record:** a choice that needs a decision record and has none, where
  the repository keeps them in it. Its guidance says which choices need one.
  Where it doesn't, go by
  [the defaults](../common/decisions.md#which-choices-need-a-record), and leave
  out a choice that you're in doubt about.
- **Stale:** a spec or record that describes what's no longer there.
- **Vague:** a decision, or a requirement of a spec, that binds, where two
  people could build different things from it, or couldn't agree on whether it's
  met. Leave out one where the difference wouldn't matter to what's built.

Having no decision record is a point only as a missing record above. Don't
suggest one for anything else that's unrecorded.

A gap is explicit, and not a misalignment, where the repository says that it
exists. A gap that's described wrongly is still a misalignment.

- **From a guardrail:** only an exclusion it lists, or an exemption that the
  [Rules](SKILL.md#rules) accept, makes a gap explicit. List an exemption as
  they say.
  [Acceptance and comments](../common/acceptance.md#accepting-a-change) says
  what accepts one.
- **Between specs, decisions and implementation:** any statement of it will do,
  such as a record's consequences, a spec's open questions or the work that a
  spec still lists. A source that doesn't bind counts too.

Confirm each misalignment by reading both sides. A search that finds nothing
isn't enough to say that something is missing.

## Report

List the most serious misalignments first. Rank by the harm they can do: a
breached guardrail or a safety gap first, then what would mislead the next
change, then the rest.

For each, give:

- what disagrees, with `file:line` for each side
- why it matters
- which side looks wrong, and the fix: change the implementation, change the
  record, or make the gap explicit. The user decides.

Where a decision and the implementation disagree, either may be wrong, so give
the fix for each. Where a decision disagrees with a guardrail, the guardrail
wins, so give the fix for the record.

Suggest a change to a record in
[the repository's way](../common/decisions.md#the-repositorys-way-wins), such as
a new record where it never edits an accepted one.

For a missing record, give these instead:

- the choice, with `file:line`
- why it needs a record
- what the record would say, or that the choice should change. The user decides.

For a vague requirement or decision, give these instead:

- the spec or record, with `file:line`, and what's vague, quoted
- the different ways to read it, and why that matters
- wording that would settle it, or the question to answer. The user decides.

Each is a `FIX`, or a `TIP` if it's vague or only about a SHOULD or SHOULD NOT.
If you found none, report `OK`. Say what you didn't compare.
