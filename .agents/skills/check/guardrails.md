# Guardrails

Check the whole repository against its guardrails, not only the recent changes.

1. Read `GUARDRAILS.md` at the root of the repository, or the file `AGENTS.md`
   names for its guardrails. If there's none, report `NOT CHECKED` and suggest
   adding one.
2. Go through every rule. For each, search all tracked files it could apply to,
   on [the default branch](SKILL.md#the-default-branch), not only the files it
   names.
3. Apply only the exclusions it lists. Also report an exclusion that no longer
   applies to anything.
4. Report each breach with the rule, `file:line` and the fix. A breach of a MUST
   or MUST NOT is a `FIX`, and of a SHOULD or SHOULD NOT is a `TIP`.
5. Say which rules can't be judged from the files, such as ones about how a
   change is made.
