# Testing

Check that a person or an agent can tell how to test a change, as that matters
for fast feedback. Only read files: [run no command](SKILL.md#rules) from the
repository, its tests and lint included.

1. **Guide.** `TESTING.md`, or a testing section in `AGENTS.md` or the README,
   says how to set up, run everything and run part of it. It marks the steps
   that change the machine.
2. **Accuracy.** Every command, path and link in the guide exists.
3. **Commands.** There is one command to test and one to lint.
4. **CI.** CI runs both on every pull request or push.
5. **Coverage.** Find code that no test covers. Report the parts that matter,
   not a list of every file.

A missing guide, a wrong command or CI that doesn't run tests and lint is a
`FIX`. Gaps in coverage are a `TIP`. Say that the tests and lint weren't run, so
the report doesn't show that they pass.
