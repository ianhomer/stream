# Alignment

Check that the guardrails, specs, decisions and implementation agree, and that
every gap between them is explicit.

## Sources

Find each where `AGENTS.md` says it is:

- **Guardrails:** `GUARDRAILS.md`, or the file `AGENTS.md` names.
- **Specs:** what the repository wants. Only agreed ones bind, so not drafts or
  wants.
- **Decisions:** only accepted records bind, so not proposed, deprecated or
  superseded ones.
- **Implementation:** the other tracked files (`git ls-files`), including code,
  config, CI, skills, agents and guides.

Say which of the first three the repository doesn't have, and compare the rest.
If it has none of them, report `NOT CHECKED`.

## Compare

Read every guardrail, agreed spec and accepted decision in full. Compare each
with the implementation and with each other. Look for:

- **Conflict:** two of them say different things.
- **Unmet:** a guardrail, requirement or decision that the implementation
  doesn't meet, or only partly meets.
- **Unrecorded:** behaviour or a choice that matters, with no spec or decision
  behind it, or beyond what they or the guardrails allow.
- **Stale:** a record that describes what is no longer there.

A gap is explicit, and not a misalignment, where the repository says that it
exists. A gap that is described wrongly is still a misalignment.

- **From a guardrail:** only an exclusion it lists, or an exemption that the
  [Rules](SKILL.md#rules) accept, makes a gap explicit. List an exemption as
  they say. [Owners](../implement-change/owners.md) says who can make one.
- **Between specs, decisions and implementation:** any statement of it will do,
  such as a record's consequences or a spec's open questions, even in a source
  that doesn't bind.

Confirm each misalignment by reading both sides. A search that finds nothing
isn't enough to say that something is missing.

## Report

Report the top five misalignments, most serious first. Rank by the harm they can
do: a breached guardrail or a safety gap first, then what would mislead the next
change, then the rest.

For each, give:

- what disagrees, with `file:line` for each side
- why it matters
- which side looks wrong, and the fix: change the implementation, change the
  record, or make the gap explicit. The user decides.

Each is a `FIX`, or a `TIP` if it is only about a SHOULD or SHOULD NOT. If you
found more than five, say how many more, without listing them. If you found
none, report `OK`. Say what you didn't compare.
