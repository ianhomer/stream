# Testing

Check that a person or an agent can tell how to test a change, and that the
tests work. Both matter for fast feedback.

1. **Guide.** `TESTING.md`, or a testing section in `AGENTS.md` or the README,
   says how to set up, run everything and run part of it. It marks the steps
   that change the machine.
2. **Accuracy.** Every command, path and link in the guide exists.
3. **Commands.** There is one command to test and one to lint.
4. **CI.** CI runs both on every pull request or push.
5. **Coverage.** Find code that no test covers. Report the parts that matter,
   not a list of every file.
6. **Run.** Run the documented test and lint commands, leaving out any that
   change the machine, reach a live service or change files in the repository,
   such as formatters and fixers. Report failures with their output. If the
   setup they need is missing, report `NOT CHECKED` and give the setup step.

A missing guide, a wrong command, a failing test or lint, or CI that doesn't run
them is a `FIX`. Gaps in coverage are a `TIP`.
