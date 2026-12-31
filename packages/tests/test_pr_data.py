import json
import unittest
from unittest import mock

from stream import pr_data

OLD = "2026-01-01T00:00:00Z"
REVIEWED = "2026-01-02T00:00:00Z"
NEW = "2026-01-03T00:00:00Z"


def review(number, body, author="app", ours=True):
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

    def test_finds_a_review_that_starts_with_exemptions(self):
        body = "**Exemptions:** one\n\n**Verdict:** Approve"
        found = pr_data.summarise(pull_request([review(1, body)]))
        self.assertEqual(found["lastReview"]["id"], 1)

    def test_gives_each_review_its_id(self):
        pr = pull_request([review(1, "one"), review(2, "two")])
        self.assertEqual(
            [r["id"] for r in pr_data.summarise(pr)["reviews"]], [1, 2]
        )

    def test_new_leaves_out_a_draft_review(self):
        draft = {**review(2, "a draft"), "submittedAt": None}
        pr = pull_request([review(1, "**Verdict:** Approve"), draft])
        self.assertEqual(pr_data.summarise(pr, only_new=True)["reviews"], [])

    def test_builds_only_on_a_review_by_the_signed_in_account(self):
        body = "**Verdict:** Approve"
        ours = review(1, body)
        theirs = review(2, body, "boss", ours=False)
        found = pr_data.summarise(pull_request([ours, theirs]), only_new=True)
        self.assertEqual(found["lastReview"]["id"], 1)
        found = pr_data.summarise(pull_request([theirs]), only_new=True)
        self.assertIsNone(found["lastReview"])

    def test_says_which_comments_the_signed_in_account_wrote(self):
        pr = pull_request(
            [review(1, "ours"), review(2, "theirs", "boss", ours=False)],
            [thread("ours", False, NEW, ours=True), thread("not", False, NEW)],
        )
        pr["comments"]["nodes"] = thread("", False, NEW, True)["comments"][
            "nodes"
        ]
        found = pr_data.summarise(pr)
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


def fetched(viewer=None):
    """What fetch gives, where GitHub says that viewer asked."""
    repository = {
        "defaultBranchRef": {"name": "trunk"},
        "pullRequest": connected(pull_request()),
    }
    data = {"repository": repository}
    if viewer:
        data["viewer"] = {"login": viewer}
    response = json.dumps({"data": data})
    with mock.patch.object(pr_data.run, "output", return_value=response):
        return pr_data.fetch(1)


class FetchTest(unittest.TestCase):
    def test_gives_the_default_branch(self):
        found = fetched()
        self.assertEqual(found["defaultBranch"], "trunk")
        self.assertEqual(found["state"], "OPEN")

    def test_takes_only_an_apps_login_as_the_agents_own(self):
        for viewer, shared in (
            ("my-agent[bot]", False),
            ("someone", True),
            ("github-actions[bot]", True),
            (None, True),
        ):
            with self.subTest(viewer=viewer):
                self.assertIs(fetched(viewer)["sharedIdentity"], shared)


if __name__ == "__main__":
    unittest.main()
