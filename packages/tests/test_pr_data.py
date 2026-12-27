import json
import unittest
from unittest import mock

from stream import pr_data

OLD = "2026-01-01T00:00:00Z"
REVIEWED = "2026-01-02T00:00:00Z"
NEW = "2026-01-03T00:00:00Z"


def review(number, body, author="boss", ours=False):
    return {
        "databaseId": number,
        "submittedAt": REVIEWED,
        "viewerDidAuthor": ours,
        "author": {"login": author},
        "commit": {"oid": f"commit{number}", "committedDate": REVIEWED},
        "body": body,
    }


def thread(name, resolved, created, ours=False):
    comment = {
        "databaseId": 1,
        "createdAt": created,
        "viewerDidAuthor": ours,
        "author": None,
        "pullRequestReview": None,
        "body": "text",
    }
    return {
        "id": name,
        "isResolved": resolved,
        "isOutdated": False,
        "path": "file",
        "line": 1,
        "comments": {"nodes": [comment]},
    }


def pull_request(reviews=(), threads=()):
    return {
        "state": "OPEN",
        "headRefOid": "head",
        "headRefName": "branch",
        "baseRefName": "main",
        "title": "title",
        "body": "body",
        "files": {
            "pageInfo": {"hasNextPage": False},
            "nodes": [{"path": "file"}],
        },
        "reviews": {"nodes": list(reviews)},
        "reviewThreads": {"nodes": list(threads)},
        "comments": {"nodes": []},
    }


def owns(login, paths):
    return login == "boss"


def summarise(pr, only_new=False):
    return pr_data.summarise(pr, only_new, owns)


class SummariseTest(unittest.TestCase):
    def test_new_leaves_out_old_resolved_threads(self):
        pr = pull_request(
            [review(1, "**Verdict:** Approve")],
            [
                thread("old", True, OLD),
                thread("open", False, OLD),
                thread("replied", True, NEW),
            ],
        )
        found = summarise(pr, only_new=True)
        ids = [t["id"] for t in found["threads"]]
        self.assertEqual(ids, ["open", "replied"])
        self.assertEqual(found["lastReview"]["commit"], "commit1")
        self.assertEqual(found["reviews"], [])

    def test_finds_a_review_that_starts_with_exemptions(self):
        body = "**Exemptions:** one\n\n**Verdict:** Approve"
        found = summarise(pull_request([review(1, body)]))
        self.assertEqual(found["lastReview"]["id"], 1)

    def test_gives_each_review_its_id(self):
        pr = pull_request([review(1, "one"), review(2, "two")])
        self.assertEqual([r["id"] for r in summarise(pr)["reviews"]], [1, 2])

    def test_new_leaves_out_a_draft_review(self):
        draft = {**review(2, "a draft"), "submittedAt": None}
        pr = pull_request([review(1, "**Verdict:** Approve"), draft])
        self.assertEqual(summarise(pr, only_new=True)["reviews"], [])

    def test_ignores_a_review_from_an_outsider(self):
        pr = pull_request([review(1, "**Verdict:** Approve", "other")])
        self.assertIsNone(summarise(pr, only_new=True)["lastReview"])

    def test_counts_a_review_by_the_signed_in_app(self):
        body = "**Verdict:** Approve"
        pr = pull_request([review(1, body, "app", ours=True)])
        found = summarise(pr, only_new=True)
        self.assertEqual(found["lastReview"]["commit"], "commit1")

    def test_marks_what_an_owner_wrote(self):
        theirs = review(2, "a comment", "other")
        found = summarise(pull_request([review(1, "mine"), theirs]))
        self.assertEqual(
            [r["byOwner"] for r in found["reviews"]], [True, False]
        )

    def test_says_which_comments_the_signed_in_account_wrote(self):
        pr = pull_request(
            [review(1, "ours", ours=True), review(2, "theirs")],
            [thread("ours", False, NEW, ours=True), thread("not", False, NEW)],
        )
        pr["comments"]["nodes"] = thread("", False, NEW, True)["comments"][
            "nodes"
        ]
        found = summarise(pr)
        threads = [t["comments"][0] for t in found["threads"]]
        for name, entries, expected in (
            ("reviews", found["reviews"], [True, False]),
            ("threads", threads, [True, False]),
            ("comments", found["comments"], [True]),
        ):
            with self.subTest(name):
                ours = [e["viewerDidAuthor"] for e in entries]
                self.assertEqual(ours, expected)


def connected(pr):
    """A PR with only one page of each list, as GitHub gives it."""
    lists = [pr[name] for name in pr_data.LISTS]
    lists += [t["comments"] for t in pr["reviewThreads"]["nodes"]]
    for found in lists:
        found["pageInfo"] = {}
    return pr


class PagesTest(unittest.TestCase):
    def rest(self, first, pages):
        found = {"nodes": [2], "pageInfo": first}
        pr_data.add_rest(found, pages.__getitem__)
        return found["nodes"]

    def test_adds_later_pages(self):
        pages = {
            "a": {
                "nodes": [3],
                "pageInfo": {"hasNextPage": True, "endCursor": "b"},
            },
            "b": {"nodes": [4], "pageInfo": {"hasNextPage": False}},
        }
        first = {"hasNextPage": True, "endCursor": "a"}
        self.assertEqual(self.rest(first, pages), [2, 3, 4])

    def test_adds_earlier_pages(self):
        pages = {"a": {"nodes": [1], "pageInfo": {"hasPreviousPage": False}}}
        first = {"hasPreviousPage": True, "startCursor": "a"}
        self.assertEqual(self.rest(first, pages), [1, 2])

    def test_gives_up_in_the_end(self):
        info = {"hasNextPage": True, "endCursor": "a"}
        with self.assertRaisesRegex(pr_data.TooMuch, "5,000 entries"):
            self.rest(info, {"a": {"nodes": [1], "pageInfo": info}})


class FetchTest(unittest.TestCase):
    def test_gives_the_default_branch(self):
        repository = {
            "defaultBranchRef": {"name": "trunk"},
            "pullRequest": connected(pull_request()),
        }
        response = json.dumps({"data": {"repository": repository}})
        with (
            mock.patch.object(pr_data.run, "output", return_value=response),
            mock.patch.object(pr_data.owners, "Owners") as found_owners,
            mock.patch.object(
                pr_data.agent, "comment_for_accept", return_value=True
            ),
            mock.patch.object(pr_data.agent, "team_owners", return_value=False),
        ):
            found = pr_data.fetch(1)
        found_owners.assert_called_once_with("trunk", teams=False)
        self.assertEqual(found["defaultBranch"], "trunk")
        self.assertEqual(found["state"], "OPEN")
        self.assertTrue(found["commentForAccept"])


class OwnersUnknownTest(unittest.TestCase):
    def test_trusts_nobody_when_it_cant_tell(self):
        repository = {
            "defaultBranchRef": {"name": "main"},
            "pullRequest": connected(pull_request()),
        }
        errors = [
            pr_data.run.CommandError(["gh"], 1, "HTTP 403"),
            pr_data.owners.Unreadable("can't read line 1"),
        ]
        for error in errors:
            with (
                self.subTest(error=error),
                mock.patch.object(
                    pr_data, "fetch_all", return_value=repository
                ),
                mock.patch.object(pr_data.owners, "Owners", side_effect=error),
                mock.patch.object(
                    pr_data.agent, "team_owners", return_value=False
                ),
                mock.patch.object(
                    pr_data.agent, "comment_for_accept", return_value=False
                ),
            ):
                found = pr_data.fetch(1)
                self.assertEqual(found["ownersUnknown"], str(error))
                self.assertEqual(found["reviews"], [])


if __name__ == "__main__":
    unittest.main()
