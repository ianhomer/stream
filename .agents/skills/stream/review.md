# Run a review

`review-pr` writes nothing to the PR. It returns the review, and you post it.

Where an earlier review of the PR from this session wasn't posted, pass it to
`review-pr`, as its description says.

If the user said not to post it, run `review-pr`, give them its result and skip
the rest of this page. For a change you made, step 3 of `stream` still runs:
pass the review's findings to `address-findings` in place of its URL. Step 4
then follows as usual.

In this page, `pr.py` is `python3 <skill-dir>/../common/pr.py`.

## Before the review

Mark the PR's latest commit as under review, so that `/check open` can tell. Get
`headRefOid` from `pr.py view <pr>`, and skip this if the PR isn't `OPEN`:

```bash
pr.py underway <headRefOid> --pr <pr>
```

If it fails, carry on.

## When the result arrives

1. **Post the review**, with the **Reviewed commit** and **Review file** that
   the result gives:

   ```bash
   pr.py review <pr> <reviewed-commit> --file <review-file>
   ```

   It posts the review and its findings, and sets the `review` status on that
   commit: `success` only when no findings are open. That isn't an approval.

   If it fails, do what it prints. It checks what's already on the PR, so
   running it again doesn't post twice. If the review file is gone, run
   `review-pr` again.
2. **Post any thread replies**, each from a file. Reopen its thread where the
   result gives one to reopen:

   ```bash
   pr.py reply <pr> <comment-id> --file <file>
   pr.py reopen <thread-id> --pr <pr>
   ```

   If a reply fails, check with `python3 <skill-dir>/../common/pr-data.py <pr>`
   that it isn't there before you send it again.
3. **Resolve the fixed threads** that the result lists under
   **Threads to resolve**:

   ```bash
   pr.py resolve <thread-id> --pr <pr>
   ```

   Only resolve a thread of a review that step 3 of `stream` covers, never one
   that a person started. A listed thread doesn't say which review raised it.
   Unless `pr-data.py` gives `sharedIdentity` as `false`, only resolve one whose
   first comment matches a finding in the review file of a review that step 3
   covers. Resolve no other thread. If one fails, tell the user.
4. **Give the user the review URL** that step 1 printed.

Never set the status of a commit that wasn't reviewed. If the head has moved
since the review started, post on the reviewed commit, and say that the new
commits need a re-review.

If `review-pr` gives no review, post nothing and say why. The commit stays
marked as under review until another review.
