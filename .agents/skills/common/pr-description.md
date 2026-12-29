# PR description

## Whose you may change

Change the description only of a PR that the account you're signed in as opened.
Never change another's, the user's included when you're signed in as something
else, by any means. `pr.py edit` refuses to, so where you don't know that you
opened it, try that: it's safe.

A description is its author's account of the change, and reviews judge the
change against it. `pr.py edit` goes by the account that opened the PR, as
that's what GitHub can show. So it can't tell apart agents that share an
account.

Where another's is out of date or lacks something, such as an exemption, leave
it. Tell the user what it should say, so that they or its author can act.

## Writing it

The description is a handover. Write for someone who hasn't seen the
conversation and can read the diff. Start with the point, and follow the
repository's voice guide, or else use plain words and short sentences.

It has two parts:

- **Why:** the problem or request, and what should be true once it's merged. The
  review judges the diff against this. It opens the description, with no
  heading.
- **Handover:** only what the reader needs to act on or decide, such as:
  - a choice you made that they didn't ask for
  - manual testing you recommend, and what it should show
  - what wasn't verified, and risks

  It goes under a `## Handover` heading, as short paragraphs with no
  subheadings. Leave the section out if there's nothing to say.

Each thing you add costs the reader attention, so leave out general advice and
anything that wouldn't change what they do.

Outside the [checklist below](#guardrails-specs-and-decisions), use a todo
(`- [ ]`) only for a step they must do themselves. An example is cleaning up an
existing machine. Say when and why.

Put a command in a `bash` block.

Don't hard-wrap it: write each paragraph and list item on one line, as GitHub
shows each newline as a line break. If you find hard breaks in a description
that you created, and it's [yours to change](#whose-you-may-change), unwrap it
and update it with `pr.py edit`. Keep the newlines that Markdown needs, such as
those between list items and in code blocks.

## Guardrails, specs and decisions

[Approving the PR](acceptance.md#accepting-a-change) approves what it changes in
the rules, so make that hard to miss. Where the PR adds, changes or removes a
guardrail, spec or decision record, list each in the Handover, after any
[exemptions](#exemptions), one line each:

```markdown
- [ ] ⚠️ **GUARDRAIL** <what changes, in 70 characters or fewer>
- [ ] ⚠️ **spec** <what changes, in 70 characters or fewer>
- [ ] ⚠️ **decision** <what changes, in 70 characters or fewer>
```

A line is for one guardrail, spec or record, not for a file. An index or README
of them doesn't count.

Leave the boxes for the reader to tick. When a later commit changes what belongs
there, update the list, keeping the ticks of lines that still say the same.

Where the repository [keeps decision records](decisions.md#when-this-applies),
also say in the Handover which of these apply:

- **One-off:** the change goes against a decision that still stands, and the
  user chose that. Name the record.
- **Ended decision:** the user asked to end it, or it's a
  [fixed exemption](exemptions.md#fixed-exemptions). Name the record, and say
  which.
- **No record:** a choice has none, as the user chose to go without, records are
  kept elsewhere, or it's unclear whether it needs one. Name the choice, and say
  which.

## Exemptions

Read [Exemptions](exemptions.md) only where one of these holds. It says what the
Handover then starts with.

- The user asks for an exemption, or declines a finding that the change breaks a
  guide, such as a guardrail or the voice.
- The change breaks a guide, or loosens one for a case.
- The description already marks ⚠️ **EXEMPTIONS**.

## Example

```markdown
The problem or request, and what should be true once this is merged.

## Handover

- [ ] ⚠️ **decision** What changes, in 70 characters or fewer

What to check or try, what wasn't verified and what could go wrong.

- [ ] A step the reader must do, when and why.
```

Don't paste the diff, list every file or claim a check that wasn't run. Leave
out checks that CI runs, whether or not you ran them too, as CI reports them
itself.
