# Context sizes

How much instruction from this repository each case of a skill loads. We track
it here, so that a change in size shows in the history. To see what the skills
read, and to try their commands, see
[Inspect what the skills load](inspect-skill-context.md).

## Regenerate

Regenerate only when asked, as [AGENTS.md](../AGENTS.md#conventions) says.

```bash
make context-sizes
```

It rewrites everything between the two `sizes` comments below, from the files in
your checkout.

## How the numbers are calculated

- **Bytes:** the size of each file, as `wc -c` counts it. This isn't characters:
  a character outside ASCII, such as `⚠️`, takes several bytes.
- **Tokens (est.):** bytes divided by 4, rounded. It's an estimate, not a
  tokeniser's count, so use it to compare, not to bill.
- **A case:** the sum of the whole files it loads, each counted once:
  - the skill's `SKILL.md`, front matter included
  - the agent definition, for a skill that runs in a subagent
  - the pages that the case has the agent follow
- **One context:** `stream` counts only its own. The other skills it runs load
  theirs in subagents, which their own rows count. `check` is the exception, as
  it runs in the same context, so `"do 5 mini"` counts it.

A page counts where the case needs what's on it. A link that only backs up what
the text already says, or that's for a case that hasn't arisen, doesn't.

A case is in a repository that keeps no decision records, unless it says
otherwise.

## What's excluded

- the `name` and `description` of installed skills and agents, which each
  session loads, except for a skill that only you can start, such as
  `backfill-specs`
- your repository's `AGENTS.md`, `CLAUDE.md`, guides, specs and decision records
- diffs, PR data and the rest of what tools and scripts print
- the code of scripts, which is run rather than read
- this repository's `docs/`, such as [the GitHub App guide](github-app.md),
  which `check stream` links to
- the harness's own instructions and tool definitions

## Limits

- The lists of what each case loads are kept by hand in
  [`context_sizes.py`](../packages/stream/context_sizes.py). Update them when a
  skill starts or stops reading a page.
- `make test` fails if a listed page is gone, or a skill or agent page is in no
  case. It can't tell whether a case lists the right pages.
- An agent may read more or less than a case lists, or only part of a page. For
  what a real session used, run `/context` in Claude Code.

<!-- sizes:start -->

## Each case

| Skill              | Case                                          | Files |  Bytes | Tokens (est.) |
| ------------------ | --------------------------------------------- | ----: | -----: | ------------: |
| `stream`           | Ordinary change                               |     2 | 17,673 |         4,418 |
| `stream`           | Spec work, readiness check included           |     6 | 29,954 |         7,488 |
| `stream`           | "do 5 mini"                                   |     8 | 41,871 |        10,468 |
| `stream`           | Continue a PR                                 |     3 | 20,368 |         5,092 |
| `implement-change` | Ordinary change                               |     8 | 22,489 |         5,622 |
| `implement-change` | A repository that asks for a spec first       |     9 | 23,556 |         5,889 |
| `implement-change` | Follow-up to an open PR                       |    10 | 25,784 |         6,446 |
| `implement-change` | Fixing a point from `check`                   |     9 | 25,132 |         6,283 |
| `implement-change` | Needing exemptions                            |     9 | 24,046 |         6,012 |
| `implement-change` | A refused push                                |    11 | 26,842 |         6,710 |
| `implement-change` | Records kept                                  |    10 | 30,153 |         7,538 |
| `review-pr`        | Ordinary review                               |     4 | 16,961 |         4,240 |
| `review-pr`        | Ordinary re-review                            |     5 | 21,508 |         5,377 |
| `review-pr`        | A PR that changes a guardrail, spec or record |     5 | 20,951 |         5,238 |
| `review-pr`        | Records kept                                  |     6 | 25,700 |         6,425 |
| `address-findings` | Ordinary run                                  |    11 | 29,363 |         7,341 |
| `address-findings` | Declining a guide breach                      |    12 | 30,920 |         7,730 |
| `address-findings` | Records kept                                  |    14 | 39,207 |         9,802 |
| `backfill-specs`   | Ordinary run                                  |     2 |  7,708 |         1,927 |
| `backfill-specs`   | No specs to follow                            |     3 |  8,372 |         2,093 |
| `backfill-specs`   | Records kept                                  |     3 | 13,671 |         3,418 |
| `check`            | `check open`                                  |     3 | 15,861 |         3,965 |
| `check`            | `check next`                                  |     4 | 18,374 |         4,594 |
| `check`            | `check mini`                                  |     5 | 19,289 |         4,822 |
| `check`            | `check stream`                                |     3 | 20,662 |         5,166 |
| `check`            | Plain `check`                                 |    13 | 40,472 |        10,118 |
| `check`            | Plain `check`, records kept                   |    15 | 47,520 |        11,880 |

## Totals

| What                                    | Files |   Bytes | Tokens (est.) |
| --------------------------------------- | ----: | ------: | ------------: |
| Skill Markdown, in `.agents/skills/`    |    42 | 160,587 |        40,147 |
| Agent definitions, in `.claude/agents/` |     3 |   2,588 |           647 |
| Both                                    |    45 | 163,175 |        40,794 |

## Each file

| File                                                  |  Bytes | Tokens (est.) |
| ----------------------------------------------------- | -----: | ------------: |
| `.agents/skills/address-findings/SKILL.md`            | 12,489 |         3,122 |
| `.agents/skills/address-findings/decision-records.md` |  2,180 |           545 |
| `.agents/skills/backfill-specs/SKILL.md`              |  6,829 |         1,707 |
| `.agents/skills/backfill-specs/format.md`             |    664 |           166 |
| `.agents/skills/check/SKILL.md`                       | 11,109 |         2,777 |
| `.agents/skills/check/alignment.md`                   |  3,575 |           894 |
| `.agents/skills/check/decision-records.md`            |  1,085 |           271 |
| `.agents/skills/check/decisions.md`                   |  1,674 |           418 |
| `.agents/skills/check/guardrails.md`                  |    785 |           196 |
| `.agents/skills/check/mini.md`                        |    915 |           229 |
| `.agents/skills/check/next.md`                        |  2,513 |           628 |
| `.agents/skills/check/open.md`                        |  3,873 |           968 |
| `.agents/skills/check/optimise.md`                    |  1,623 |           406 |
| `.agents/skills/check/safety.md`                      |  3,173 |           793 |
| `.agents/skills/check/testing.md`                     |    883 |           221 |
| `.agents/skills/check/voice.md`                       |    796 |           199 |
| `.agents/skills/common/acceptance.md`                 |  2,695 |           674 |
| `.agents/skills/common/commands.md`                   |    319 |            80 |
| `.agents/skills/common/committing.md`                 |    896 |           224 |
| `.agents/skills/common/decision-records.md`           |  5,963 |         1,491 |
| `.agents/skills/common/decisions-in-a-change.md`      |  1,701 |           425 |
| `.agents/skills/common/decisions.md`                  |    879 |           220 |
| `.agents/skills/common/exemptions.md`                 |  1,557 |           389 |
| `.agents/skills/common/logging.md`                    |    638 |           160 |
| `.agents/skills/common/others-code.md`                |  1,534 |           384 |
| `.agents/skills/common/pr-description.md`             |  3,990 |           998 |
| `.agents/skills/common/pushing.md`                    |  1,761 |           440 |
| `.agents/skills/common/remediation.md`                |  2,643 |           661 |
| `.agents/skills/common/spec-first.md`                 |  1,067 |           267 |
| `.agents/skills/common/verify.md`                     |  2,185 |           546 |
| `.agents/skills/common/workflow-protection.md`        |  2,273 |           568 |
| `.agents/skills/common/worktrees.md`                  |  1,647 |           412 |
| `.agents/skills/implement-change/SKILL.md`            | 11,351 |         2,838 |
| `.agents/skills/review-pr/SKILL.md`                   | 14,408 |         3,602 |
| `.agents/skills/review-pr/decision-records.md`        |  2,776 |           694 |
| `.agents/skills/review-pr/re-review.md`               |  4,547 |         1,137 |
| `.agents/skills/stream/SKILL.md`                      | 15,626 |         3,906 |
| `.agents/skills/stream/healthcheck.md`                |  8,674 |         2,168 |
| `.agents/skills/stream/picked.md`                     |  4,909 |         1,227 |
| `.agents/skills/stream/ready.md`                      |  2,807 |           702 |
| `.agents/skills/stream/review.md`                     |  2,047 |           512 |
| `.agents/skills/stream/spec.md`                       |  7,528 |         1,882 |
| `.claude/agents/change-implementer.md`                |    903 |           226 |
| `.claude/agents/findings-fixer.md`                    |    649 |           162 |
| `.claude/agents/pr-reviewer.md`                       |  1,036 |           259 |

<!-- sizes:end -->
