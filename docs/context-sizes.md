# Context sizes

How much instruction from this repository each case of a skill loads. We track
it here, so that a change in size shows in the history. To see what the skills
read, and to try their commands, see
[Inspect what the skills load](inspect-skill-context.md).

## Regenerate

```bash
make context-sizes
```

It rewrites everything between the two `sizes` comments below, from the files in
your checkout. Run it when you change a skill or agent, and commit the result.
Nothing checks that you did, so the figures can be out of date.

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

- the `name` and `description` of every installed skill and agent, which each
  session loads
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
| `stream`           | Ordinary change                               |     2 | 16,415 |         4,104 |
| `stream`           | Spec work, readiness check included           |     5 | 25,117 |         6,279 |
| `stream`           | "do 5 mini"                                   |     8 | 38,701 |         9,675 |
| `stream`           | Continue a PR                                 |     3 | 18,924 |         4,731 |
| `implement-change` | Ordinary change                               |     7 | 19,101 |         4,775 |
| `implement-change` | Follow-up to an open PR                       |     9 | 22,237 |         5,559 |
| `implement-change` | Fixing a point from `check`                   |     8 | 20,999 |         5,250 |
| `implement-change` | Needing exemptions                            |     8 | 23,682 |         5,920 |
| `implement-change` | A refused push                                |    10 | 23,295 |         5,824 |
| `implement-change` | Records kept                                  |     9 | 27,067 |         6,767 |
| `implement-change` | Records kept, fixing what one exempts         |    10 | 28,402 |         7,100 |
| `review-pr`        | Ordinary review                               |     4 | 16,207 |         4,052 |
| `review-pr`        | Ordinary re-review                            |     5 | 20,777 |         5,194 |
| `review-pr`        | A PR that changes a guardrail, spec or record |     5 | 20,067 |         5,017 |
| `review-pr`        | A guide breach with no exemption entry        |     5 | 18,952 |         4,738 |
| `review-pr`        | A PR that makes an exemption                  |     6 | 23,533 |         5,883 |
| `review-pr`        | Records kept                                  |     6 | 25,504 |         6,376 |
| `address-findings` | Ordinary run                                  |    10 | 27,507 |         6,877 |
| `address-findings` | Declining a guide breach                      |    11 | 32,088 |         8,022 |
| `address-findings` | Records kept                                  |    13 | 37,653 |         9,413 |
| `backfill-specs`   | Ordinary run                                  |     6 | 16,114 |         4,028 |
| `backfill-specs`   | No guide to specs                             |     7 | 16,762 |         4,190 |
| `check`            | `check open`                                  |     3 | 14,589 |         3,647 |
| `check`            | `check next`                                  |     4 | 16,876 |         4,219 |
| `check`            | `check mini`                                  |     5 | 17,791 |         4,448 |
| `check`            | `check stream`                                |     3 | 19,835 |         4,959 |
| `check`            | Plain `check`                                 |    13 | 39,013 |         9,753 |
| `check`            | Plain `check`, records kept                   |    15 | 46,193 |        11,548 |

## Totals

| What                                    | Files |   Bytes | Tokens (est.) |
| --------------------------------------- | ----: | ------: | ------------: |
| Skill Markdown, in `.agents/skills/`    |    42 | 156,076 |        39,019 |
| Agent definitions, in `.claude/agents/` |     3 |   2,553 |           638 |
| Both                                    |    45 | 158,629 |        39,657 |

## Each file

| File                                                  |  Bytes | Tokens (est.) |
| ----------------------------------------------------- | -----: | ------------: |
| `.agents/skills/address-findings/SKILL.md`            | 12,004 |         3,001 |
| `.agents/skills/address-findings/decision-records.md` |  2,180 |           545 |
| `.agents/skills/backfill-specs/SKILL.md`              |  6,905 |         1,726 |
| `.agents/skills/backfill-specs/format.md`             |    648 |           162 |
| `.agents/skills/check/SKILL.md`                       | 10,185 |         2,546 |
| `.agents/skills/check/alignment.md`                   |  3,645 |           911 |
| `.agents/skills/check/decision-records.md`            |  1,068 |           267 |
| `.agents/skills/check/decisions.md`                   |  1,774 |           444 |
| `.agents/skills/check/guardrails.md`                  |    757 |           189 |
| `.agents/skills/check/mini.md`                        |    915 |           229 |
| `.agents/skills/check/next.md`                        |  2,287 |           572 |
| `.agents/skills/check/open.md`                        |  3,525 |           881 |
| `.agents/skills/check/optimise.md`                    |  1,623 |           406 |
| `.agents/skills/check/safety.md`                      |  3,013 |           753 |
| `.agents/skills/check/testing.md`                     |    883 |           221 |
| `.agents/skills/check/voice.md`                       |    756 |           189 |
| `.agents/skills/common/acceptance.md`                 |  2,509 |           627 |
| `.agents/skills/common/commands.md`                   |    319 |            80 |
| `.agents/skills/common/decision-records.md`           |  6,112 |         1,528 |
| `.agents/skills/common/decisions-in-a-change.md`      |  1,854 |           464 |
| `.agents/skills/common/decisions.md`                  |    879 |           220 |
| `.agents/skills/common/exemptions.md`                 |  4,581 |         1,145 |
| `.agents/skills/common/fixed-exemptions.md`           |  1,335 |           334 |
| `.agents/skills/common/logging.md`                    |    638 |           160 |
| `.agents/skills/common/others-code.md`                |  1,534 |           384 |
| `.agents/skills/common/pr-description.md`             |  3,860 |           965 |
| `.agents/skills/common/pushing.md`                    |  1,602 |           400 |
| `.agents/skills/common/remediation.md`                |  1,898 |           474 |
| `.agents/skills/common/verify.md`                     |  2,185 |           546 |
| `.agents/skills/common/workflow-protection.md`        |  2,273 |           568 |
| `.agents/skills/common/worktrees.md`                  |  1,647 |           412 |
| `.agents/skills/implement-change/SKILL.md`            |  8,989 |         2,247 |
| `.agents/skills/review-pr/SKILL.md`                   | 13,689 |         3,422 |
| `.agents/skills/review-pr/decision-records.md`        |  3,185 |           796 |
| `.agents/skills/review-pr/exemptions.md`              |  2,745 |           686 |
| `.agents/skills/review-pr/re-review.md`               |  4,570 |         1,142 |
| `.agents/skills/stream/SKILL.md`                      | 14,368 |         3,592 |
| `.agents/skills/stream/healthcheck.md`                |  8,771 |         2,193 |
| `.agents/skills/stream/picked.md`                     |  4,495 |         1,124 |
| `.agents/skills/stream/ready.md`                      |  2,807 |           702 |
| `.agents/skills/stream/review.md`                     |  2,047 |           512 |
| `.agents/skills/stream/spec.md`                       |  5,016 |         1,254 |
| `.claude/agents/change-implementer.md`                |    903 |           226 |
| `.claude/agents/findings-fixer.md`                    |    649 |           162 |
| `.claude/agents/pr-reviewer.md`                       |  1,001 |           250 |

<!-- sizes:end -->
