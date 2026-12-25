import json
import unittest
from unittest import mock

from stream import pr_data

OLD = "2026-01-01T00:00:00Z"
REVIEWED = "2026-01-02T00:00:00Z"
NEW = "2026-01-03T00:00:00Z"


def review(number, body, association="OWNER", ours=False):
    return {
        "databaseId": number,
        "submittedAt": REVIEWED,
        "viewerDidAuthor": ours,
        "authorAssociation": association,
        "author": {"login": "someone"},
        "commit": {"oid": f"commit{number}", "committedDate": REVIEWED},
        "body": body,
    }


def thread(name, resolved, created):
    comment = {
        "databaseId": 1,
        "createdAt": created,
        "authorAssociation": "OWNER",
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
        "files": {"pageInfo": {"hasNextPage": False}, "nodes": []},
        "reviews": {"nodes": list(reviews)},
        "reviewThreads": {"nodes": list(threads)},
        "comments": {"nodes": []},
    }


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
        found = pr_data.summarise(pr, only_new=True)
        ids = [t["id"] for t in found["threads"]]
        self.assertEqual(ids, ["open", "replied"])
        self.assertEqual(found["lastReview"]["commit"], "commit1")
        self.assertEqual(found["reviews"], [])

    def test_new_leaves_out_a_draft_review(self):
        draft = {**review(2, "a draft"), "submittedAt": None}
        pr = pull_request([review(1, "**Verdict:** Approve"), draft])
        self.assertEqual(pr_data.summarise(pr, only_new=True)["reviews"], [])

    def test_ignores_a_review_from_an_outsider(self):
        pr = pull_request([review(1, "**Verdict:** Approve", "NONE")])
        self.assertIsNone(pr_data.summarise(pr, only_new=True)["lastReview"])

    def test_counts_a_review_by_the_signed_in_app(self):
        body = "**Verdict:** Approve"
        pr = pull_request([review(1, body, "CONTRIBUTOR", ours=True)])
        found = pr_data.summarise(pr, only_new=True)
        self.assertEqual(found["lastReview"]["commit"], "commit1")

    def test_stops_when_there_is_another_page(self):
        pr = pull_request()
        pr["files"]["pageInfo"]["hasNextPage"] = True
        with self.assertRaisesRegex(pr_data.TooMuch, "too much to fetch"):
            pr_data.summarise(pr)


class FetchTest(unittest.TestCase):
    def test_gives_the_default_branch(self):
        repository = {
            "defaultBranchRef": {"name": "trunk"},
            "pullRequest": pull_request(),
        }
        response = json.dumps({"data": {"repository": repository}})
        with mock.patch.object(pr_data.run, "output", return_value=response):
            found = pr_data.fetch(1)
        self.assertEqual(found["defaultBranch"], "trunk")
        self.assertEqual(found["state"], "OPEN")


if __name__ == "__main__":
    unittest.main()
