# Re-review

Follow this for a re-review, as `SKILL.md` step 1 says. The last review is
`lastReview` in the PR data, the usable earlier one in the arguments, or both:
then check what either left open.

"`SKILL.md` step" means a step in [SKILL.md](SKILL.md), which you've already
read, not one here. Its Rules apply here too.

A re-review is narrow, which keeps feedback quick. It covers the findings still
open and the commits since the last review, not the whole PR again.

1. **Gather only what's new.** The output of `pr-setup.py` from `SKILL.md` step
   1 has all you need: don't fetch reviews, comments or the diff again. Its diff
   is what changed since the last review.

   The findings to check are those the last review left open and those raised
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
   one. The PR's own change does settle it where it now passes as a reversal.
   Judge it, and a finding about a missing or untrue record, by
   [Decisions in a review](decision-records.md) again, read from where
   `SKILL.md` step 2 says.

   Check every reversal and exemption in the PR again, as the description or a
   fix may have changed. Look for them in the last review and the description.
   One that the PR still makes, but that no longer passes, is a finding.

   Then try to break the new commits, as `SKILL.md` step 4 says, including
   anything they break that was fixed earlier. Read other files only as far as
   the findings and that step need.

   If the output says the diff is of the whole PR, review all of it. That's
   because the last reviewed commit is unavailable or the branch was rebased.
3. **Always give a new review** of the reviewed commit, as in `SKILL.md` step 7,
   even when nothing is left. List any exemptions again, then any reversals, as
   that step says, straight after the opening line.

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

   Neither of those two is enough to decline a guide breach. An exemption that
   counts settles it, as `SKILL.md` step 4 says.

   Either can be enough for a conflict with a spec or a decision, as
   [Declined findings](../common/acceptance.md#declined-findings) says. The same
   goes for a decision record that's missing, or that the change makes untrue.

   Any other comment, or a resolved thread, leaves a finding open.

   Where the PR description's Handover has an unticked or ticked box for a check
   of a fix that only the user can run, such as one that changes their machine,
   that check doesn't keep its finding open. A check that fails, or that the
   agent could have run, still does.

   List under **Threads to resolve** in your result each unresolved thread whose
   finding you confirm is fixed, with its thread ID, `file:line` and what the
   finding was. List it only where all of these hold:

   - its first comment is a review's finding, with `viewerDidAuthor` `true`
   - no reply there disputes the fix or asks something unanswered
   - where a reply says that a check is left for the user, the PR description's
     Handover has a box for it

4. **New findings** each go in `findings`, as in `SKILL.md` step 7. If an
   earlier finding is still open, don't add a duplicate. Give a thread reply
   instead, under **Thread replies** in your result:

   - the comment ID to reply to
   - the text: what's left and how to fix it
   - the thread ID to reopen, if the thread is resolved

   It still counts in `open`.

   An open finding from a review that isn't on the PR has no thread. Put it in
   `findings`, so that it's posted if this review is.
