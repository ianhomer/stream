# Optimise

Recommend five ways to get the same result from the repository for less, without
changing any of the functionality.

## Steps

1. **Read what the repository does and must keep doing:** its README,
   `AGENTS.md` and, where it has them, its guardrails, specs and decisions.
2. **Find candidates** in the code, tests, docs, agent instructions, build and
   CI config and recent history, where the same result could be had with less
   time, tokens, context, calls, CI minutes, dependencies or duplicated code or
   text. Use the points from any check already run in this conversation. Don't
   run the other checks just for this.
3. **Keep only those that change nothing:** what everything does, prints and
   accepts stays the same. Leave out any that would change functionality or
   weaken a safeguard, such as a check, test, permission or time limit, and any
   where you can't tell.
4. **Leave out work in flight** and what has been ruled out, as
   [next](next.md#steps) says.
5. **Confirm each one** by reading the files it is about, and whatever uses what
   it would change.

## Report

List the top five, or the number asked for, the biggest saving for the effort
first, with IDs `CO1` onwards, kept as [Report](SKILL.md#report) says for
points. Where asked for further candidates, list ones not listed yet. For each,
give:

- the change, in one line
- the evidence, with `file:line`
- the saving, measured where reading is enough to measure it, such as a count of
  lines or calls, and otherwise said to be an estimate
- why behaviour is unchanged

If there are fewer than that, list only those. Don't pad the list. Say what you
didn't look at. These are recommendations, not failures, so don't report `OK` or
`FIX`.
