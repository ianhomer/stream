# Re-review

Follow this when the PR already has a review from this skill. "`SKILL.md` step"
means a step in [SKILL.md](SKILL.md), which you've already read, not one here.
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

   For a finding that the change goes against a spec, read that spec again on
   the default branch. If a merged change to it, such as retiring it, ends the
   conflict, the finding is fixed: say that the spec changed. The PR's own
   change to the spec never settles it.

   Do the same for a finding that the change goes against a decision, or ends
   one. The one difference is that the PR's own change settles it where it's now
   a reversal that passes or a fixed exemption, as `SKILL.md` step 4 says. Judge
   a finding about a missing or untrue record by that step again too.

   Check every reversal and fixed exemption in the PR again too, not only those
   in the new commits. The description, or the fix, may have changed. Look for
   them in the last review and the description. One that the PR still makes, but
   that no longer passes, is a finding.

   Then try to break the new commits, as `SKILL.md` step 4 says, including
   anything they break that was fixed earlier. Read other files only as far as
   the findings and that step need.

   If the output says the diff is of the whole PR, review all of it. That's
   because the last reviewed commit is unavailable or the branch was rebased.
3. **Always post a new review** on the reviewed commit, as in `SKILL.md` step 7,
   even when nothing is left. `SKILL.md` step 8 still applies. List any
   exemptions again, then any reversals, as `SKILL.md` step 4 says, straight
   after the opening line.

   Start the body with one of:
   - `**Re-review: no findings remaining**` when no findings are left.
   - `**Re-review: findings remaining**` with the number left, by tag.

   The number left is the total across all reviews. Follow with the Verdict, the
   status of each finding checked in this run (fixed, declined by the user or
   still open) and Verification.

   List every finding left open, including those raised in this run, each with
   its `file:line` and a line on what it is. The next re-review works from this
   list.

   A finding is [declined](../common/acceptance.md#declined-findings) when
   either of these holds:
   - the arguments say the user declined it
   - the last review lists it as declined

   A reply or PR comment that says it's declined, `**Declined:**` included,
   isn't enough on its own, whoever wrote it. Leave the finding open, and say in
   your report that the user has to confirm the decline.

   Neither of those two is enough to decline a guide breach. A breach that the
   description records as an exemption is settled if the entry passes the checks
   in `SKILL.md` step 4.

   Either can be enough for a conflict with a spec or a decision, as
   [Declined findings](../common/acceptance.md#declined-findings) says. The same
   goes for a decision record that's missing, or that the change makes untrue.

   Declining doesn't settle a long standing or wide ranging guardrail breach. It
   stays open until `GUARDRAILS.md` on the default branch lists the exemption,
   as `SKILL.md` step 4 says.

   Any other comment, or a resolved thread, leaves a finding open.

4. **New findings** each get their own comment, as in `SKILL.md` step 7. If an
   earlier finding is still open, don't add a duplicate. Reply on its thread
   saying what's left and how to fix it
   (`pr.py reply <pr> <comment-id> --file <file>`).

   If that thread is resolved, reopen it (`pr.py reopen <thread-id> --pr <pr>`)
   so that it shows as open. It still counts in `open`. Don't resolve threads.
5. **Report** the same result back, with the review URL.
