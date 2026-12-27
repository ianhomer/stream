# Re-review

Follow this when the PR already has a review from this skill. "`SKILL.md` step"
means a step in [SKILL.md](SKILL.md), which you have already read, not one here.
Its Rules apply here too.

A re-review is narrow, which keeps feedback quick. It covers the findings still
open and the commits since the last review, not the whole PR again.

1. **Gather only what's new.** The output of `pr-setup.py` from `SKILL.md` step
   1 has all you need: don't fetch reviews, comments or the diff again. Its diff
   is what changed since the last review.

   The findings to check are those `lastReview` left open and those raised
   since. A finding it reports as fixed or declined is checked again only if its
   thread is unresolved, or a reply or comment since disputes it. If a finding
   to check isn't in the output, run `pr-data.py <pr>`, without `--new`, to get
   it.

2. **Check those findings and the new commits.** `SKILL.md` steps 2, 4, 5 and 6
   still apply to the new commits, including never running anything that changes
   the machine. Check each finding against the code in the worktree, not just
   the reply or the resolved state of its thread.

   Then review the diff for new issues, including anything it breaks that was
   fixed earlier. Read other files only as far as the findings and the diff
   need.

   If the output says the diff is of the whole PR, review all of it. That is
   because the last reviewed commit is unavailable or the branch was rebased.
3. **Always post a new review** on the reviewed commit, as in `SKILL.md` step 7,
   even when nothing is left. `SKILL.md` step 8 still applies. List any
   exemptions again, as `SKILL.md` step 4 says, after the opening line.

   Start the body with one of:
   - `**Re-review: no findings remaining**` when no findings are left.
   - `**Re-review: findings remaining**` with the number left, by tag.

   The number left is the total across all reviews. Follow with the Verdict, the
   status of each finding checked in this run (fixed, declined by an owner or
   still open) and Verification.

   List every finding left open, including those raised in this run, each with
   its `file:line` and a line on what it is. The next re-review works from this
   list.

   A finding is declined by an owner when either of these holds:
   - the arguments say an owner declined it
   - comments on it count as [Owners](../common/owners.md#on-a-pull-request)
     says

   The arguments are never enough to decline a guide breach. A breach that the
   description records as an exemption is settled if the entry passes the checks
   in `SKILL.md` step 4.

   No comment declines a long standing or wide ranging guardrail breach. It
   stays open until `GUARDRAILS.md` on the default branch lists the exemption,
   as `SKILL.md` step 4 says.

   The comment is a reply to the finding or, if it has no thread, a PR comment
   that names it. Any other comment, or a resolved thread, leaves it open. If
   the PR data has `ownersUnknown`, say so.

4. **New findings** each get their own comment, as in `SKILL.md` step 7. If an
   earlier finding is still open, don't add a duplicate. Reply on its thread
   saying what is left (`pr.py reply <pr> <comment-id> --file <file>`).

   If that thread is resolved, reopen it (`pr.py reopen <thread-id> --pr <pr>`)
   so that it shows as open. It still counts in `open`. Don't resolve threads.
5. **Report** the same result back, with the review URL.
