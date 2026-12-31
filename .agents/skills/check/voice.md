# Voice

Check that what the repository says is in its tone of voice.

1. Read `VOICE.md` at the root of the repository, or the file `AGENTS.md` names
   for its voice. If there's none, report `NOT CHECKED` and suggest adding one.
2. Go through every rule against all the prose in the tracked files of
   [the default branch](SKILL.md#the-default-branch): docs, skills, agents, code
   comments and messages shown to people. Read the files, as a search for known
   phrases misses most breaches. Skip generated and third party files, and text
   quoted as an example of what not to write.
3. Report each breach with the rule, `file:line` and suggested wording. Mark
   each:
   - `FIX`: a breach of a MUST or MUST NOT, or of a rule with no key word
   - `TIP`: a breach of a SHOULD or SHOULD NOT
