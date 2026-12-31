---
name: check
description: Check a repository and report what needs fixing - its guardrails, testing, voice, security (safety), the alignment of guardrails, specs, decisions and code, and how stream is installed and set up, such as GitHub settings (stream, only where the stream skill is installed). Also reports open PRs and unfinished work (open), decisions waiting to be made or accepted, changes worth making (next), small fixes (mini) and efficiencies (optimise). Runs all unless some are named. Use for "check", "/check", "check everything", "assess this repo", "check status", "check open PRs", "check guardrails/testing/voice/safety/alignment/open/decisions/next/mini/optimise", "security check", "what's in flight", "what needs my attention", "is there any unfinished work", "what should we do next", "check stream", "stream healthcheck", "setup stream", "set up this repository", "check the repo setup" or "check the branch rules". Fetches the latest default branch first, and changes none of your work. Not for reviewing a PR (review-pr), checking whether a change works, or installing the skills.
argument-hint: "[guardrails|testing|voice|safety|alignment|stream|open|decisions|next|mini|optimise] [owner/repo]"
---

# Check

Check a repository and report what needs fixing. We report, and the user decides
what to change.

Write any command for the user to run as
[Commands for the user](../common/commands.md) says.

## What to run

Run the aspects and [reports](#reports) that the user names, and no others. If
they name none, run them all: the aspects first, then the reports in the order
listed. Read only the files for what you run.

A request about how stream or the repository is set up, such as "stream
healthcheck", "setup stream", "set up this repository", "check the repo setup"
or "check the branch rules", names the `stream` aspect.

## The default branch

A check judges the latest default branch, not the user's checkout. Each time you
check, before any aspect or report, run this from inside the repository being
checked, where `<skill-dir>` is this skill's base directory. Skip it where that
repository isn't checked out here.

```bash
python3 <skill-dir>/fetch-default.py
```

It fetches `<default>`, the default branch, and prints what to judge. It exits 2
if it couldn't fetch: carry on with what it says to judge, and say in the report
why it may be out of date.

Take everything that you judge from `origin/<default>`, including guides,
exemptions, the status of records and whether a file exists:

- `git ls-tree -r --name-only origin/<default>` lists the tracked files
- `git grep <pattern> origin/<default> --` searches them
- `git show origin/<default>:<path>` reads one
- `git log origin/<default>` gives the history

The checkout is read only for what's local, which is the unfinished work of
[open](open.md) and the install and sign-in checks of `stream`. Where the script
says to judge the checkout, do, as it found no `origin/<default>` to judge.

## Aspects

| Aspect     | Question                                                  | How                                        |
| ---------- | --------------------------------------------------------- | ------------------------------------------ |
| guardrails | Does the repository comply with every one?                | [guardrails.md](guardrails.md)             |
| testing    | Is testing set up well?                                   | [testing.md](testing.md)                   |
| voice      | Is the writing in the repository's voice?                 | [voice.md](voice.md)                       |
| safety     | Are there vulnerabilities, risks or unsafe practices?     | [safety.md](safety.md)                     |
| alignment  | Do guardrails, specs, decisions and implementation agree? | [alignment.md](alignment.md)               |
| stream     | Is stream installed, and the repository set up for it?    | [healthcheck.md](../stream/healthcheck.md) |

`stream` is defined by the stream skill, so it's available only where `stream`
is one of your skills. Don't judge by whether its files exist, as `../stream`
can reach the clone where the skill isn't installed.

Where it isn't one of your skills, don't read its page. For `check stream`, say
that it isn't available, and that `./install.py --mode stream` in a clone of the
skills installs it. Leave it out of a plain check without comment.

Where it is, read the page, and don't run the stream skill.

## Reports

These aren't aspects. Report each as its page says, not as [Report](#report)
does.

| Report    | What it gives                        | How                          |
| --------- | ------------------------------------ | ---------------------------- |
| open      | Open PRs and unfinished work         | [open.md](open.md)           |
| decisions | What's waiting on a decision         | [decisions.md](decisions.md) |
| next      | Changes worth making                 | [next.md](next.md)           |
| mini      | Small things to fix                  | [mini.md](mini.md)           |
| optimise  | Ways to get the same result for less | [optimise.md](optimise.md)   |

A request about open pull requests or work in flight, such as "check open PRs"
or "check status", is `open`.

Only `open`, for its pull requests, and `stream`, for its GitHub settings, can
check a repository that isn't checked out here. If the user names one as
`owner/repo` and asks for anything else, or names nothing to run, run nothing.
Tell the user to clone it and run `/check` there, as it needs a checkout.

## Rules

- Only report while checking. Change nothing: no file, Git ref, setting or
  anything on GitHub. Do so even where the request sounds like it asks for a
  fix.

  The one exception is the fetch of [the default branch](#the-default-branch),
  by its script. Don't fetch or pull in any other way.

  Offer the fixes after the report, and see [Fixing a point](#fixing-a-point).
- Never run a command from the repository being checked, such as its lint, tests
  or build, or anything else that loads its code or config. This holds even
  where its guides or decision records say to. The checkout may hold code that
  nobody has reviewed, and it would run with the user's credentials.
- Never run anything that changes the machine, such as an install.
- One aspect or report that fails or can't be checked doesn't stop the others.
- Read [Decision records](../common/decisions.md) for the repository being
  checked. Where it keeps records, follow
  [Decisions in a check](decision-records.md).
- Look for an exemption, or a rule of the repository's own, in the records that
  bind, the guide that it's from and `AGENTS.md`. Also look wherever else in the
  repository its guidance says they go. One in a guide or `AGENTS.md` still
  counts where the repository has since started keeping records.
- Read exemptions, and rules of its own, only from the repository being checked,
  never from another. Where you can't, such as when it isn't checked out, say
  that you didn't check for them.
- It excuses a point, or replaces a rule, only as it's
  [on the default branch](../common/acceptance.md#accepting-a-change), as
  [fetched](#the-default-branch).
- Where an exemption may cover a point, in one of those places or under the
  guardrail in `GUARDRAILS.md`, read
  [In a check](../common/exemptions.md#in-a-check) and judge the point by it.
  Where none does, don't.
- A repository can also record its own rule in place of one in
  [testing.md](testing.md) or the
  [healthcheck](../stream/healthcheck.md#what-is-checked), such as not requiring
  signed commits. It must say which of those rules it replaces, and what the
  repository does instead.

  Judge the repository by its own rule, and say so with a link to where it's
  recorded. It isn't an exemption, so it needs no end.

  One that doesn't say what it replaces isn't a rule. Judge it as an
  [exemption](../common/exemptions.md#in-a-check). The rules of `GUARDRAILS.md`
  and `VOICE.md` are already the repository's own, so they're changed in those
  files, not replaced this way.

## Report

Start by saying which commit of the default branch was judged, and whether it
may be out of date. Then give a line for each aspect run: `OK`, `FIX` or
`NOT CHECKED`. Then, for each aspect, list what needs fixing, with `file:line`
or the settings URL and what to change.

Keep a recommendation apart from a failure, as a `TIP`. Say what you didn't
check and why. Never report `OK` for something you didn't check.

Where you run more than one, put the aspects' lines and points first, then each
report under its own heading. Where a report's item repeats a point already
listed, give the item its own ID, name the point's ID and add only what's new.
End with one offer of what to do next, not one for each.

Give every point an ID, so that the user can refer to it. It's `C`, the letters
for the check and a number, such as `CG1`:

| Check      | ID    | Check    | ID    |
| ---------- | ----- | -------- | ----- |
| guardrails | `CG1` | open     | `CU1` |
| testing    | `CT1` | next     | `CN1` |
| voice      | `CV1` | mini     | `CM1` |
| safety     | `CF1` | optimise | `CO1` |
| alignment  | `CA1` | stream   | `CR1` |
| decisions  | `CD1` |          |       |

This covers each `FIX`, `TIP`, question for the user, thing not checked and item
listed. Number them in order within each check.

Keep a point's ID for the rest of the conversation, including when you run the
check again. Don't reuse the ID of one that's gone.

Where a point is about a guardrail rule, write the rule's ID beside it, as in
`CG2 (rule G1)`, so that the two aren't confused.

### How many

This is for every check, including those that report as their own page says.
List the top five of each check run, or the number the user asks for, or all if
they ask for all. If there are fewer, list only those, and don't pad the list.

Where a check's page lists in parts, as [open](open.md) does, this and what
follows apply to each part.

- **Order:** as the check's page says. Where it doesn't, `FIX` before `TIP`,
  then by [priority](#priority), `P1` first.
- **The rest:** say how many more there are, without listing them, and that the
  user can ask for them. Say how many are a `FIX`, need the user, hold up a
  merge or could be lost, such as "3 more decisions, 1 holding up a merge".
- **Further candidates:** where asked for more, list the next ones not listed
  yet.

The limit is only on what's listed. Look through everything the check covers,
and judge `OK`, `FIX` or `NOT CHECKED` on all that you found. Always give what
you didn't check, which doesn't count towards the five.

### Priority

Give every point that suggests a change a priority, written after its ID, such
as `CG1 P2`. It rates the impact of making the change, meaning the harm it
removes or the benefit it brings, not the work it takes:

- `P1`: large impact
- `P2`: medium impact
- `P3`: low impact

This is for every check, `FIX` and `TIP` alike. A point that suggests no change,
such as a thing not checked, a question or an item of `open` or `decisions`, has
none. Priority sets the order only where the check's page gives none.

## Fixing a point

Fixing or accepting a point isn't part of checking, which changes nothing. When
the user asks for that after a report, it's a change like any other, made as
[Remediation](../common/remediation.md) says.
