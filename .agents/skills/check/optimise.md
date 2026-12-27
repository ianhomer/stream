# Optimise

Recommend ways to get the same result from the repository for less, without
changing any of the functionality.

## Steps

1. **Read what the repository does and must keep doing:** its README,
   `AGENTS.md` and, where it has them, its guardrails, specs and decisions.
2. **Find candidates** where the same result could be had with less of these:
   - time, tokens or context
   - calls or CI minutes
   - dependencies
   - duplicated code or text

   Look in the code, tests, docs, agent instructions, build and CI config and
   recent history. Use the points from any check already run in this
   conversation. Don't run the other checks just for this.
3. **Keep only those that change nothing:** what everything does, prints and
   accepts stays the same. Leave out any that would change functionality or
   weaken a safeguard, such as a check, test, permission or time limit. Leave
   out any where you can't tell.
4. **Leave out work in flight** and what has been ruled out, as
   [next](next.md#steps) says.
5. **Confirm each one** by reading the files it is about, and whatever uses what
   it would change.

## Report

List the biggest saving for the effort first, with IDs `CO1` onwards.
[Report](SKILL.md#report) says how many to list and how to keep the IDs. For
each, give:

- the change, in one line
- the evidence, with `file:line`
- the saving, measured where reading is enough to measure it, such as a count of
  lines or calls, and otherwise said to be an estimate
- why behaviour is unchanged

Say what you didn't look at. These are recommendations, not failures, so don't
report `OK` or `FIX`.
