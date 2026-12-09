import os
import sys
import unittest
from types import SimpleNamespace

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from workflows import review as reviews  # noqa: E402

REPO = "org/repo"
HOST = "https://git.example.com"
SHA_A = "a" * 40
DRAFT_TWO_INLINE = "# Draft\n\n## Event: REQUEST_CHANGES\nWhy: x\n\n## Body\ny\n\n## Inline comments\n\n### 1. a.js:1\nz\n\n### 2. b.js:2\nz\n"


def no_draft(_path):
    return None


class DraftFactsTest(unittest.TestCase):
    def test_reads_the_event(self):
        event, _ = reviews.draft_facts(DRAFT_TWO_INLINE)
        self.assertEqual(event, "REQUEST_CHANGES")

    def test_counts_inline_comments(self):
        _, inline = reviews.draft_facts(DRAFT_TWO_INLINE)
        self.assertEqual(inline, 2)

    def test_headings_before_the_inline_section_are_not_counted(self):
        _, inline = reviews.draft_facts("### not a comment\n## Event: APPROVE\n## Inline comments\n")
        self.assertEqual(inline, 0)

    def test_missing_draft_gives_no_facts(self):
        self.assertEqual(reviews.draft_facts(None), (None, None))


class BuildRowsTest(unittest.TestCase):
    def test_stages_come_out_in_report_order(self):
        state = {
            "awaiting": [f"{REPO}#1"],
            "running": {f"{REPO}#2": {"head": SHA_A}},
            "pending": [{"key": f"{REPO}#3", "url": "u"}],
            "held": {f"{REPO}#4": {"decision": "approve", "head": SHA_A}},
            "reviewed": {f"{REPO}#1": {"head": SHA_A}, f"{REPO}#4": {"head": SHA_A}},
        }
        stages = [row["stage"] for row in reviews.build_rows(state, no_draft)]
        self.assertEqual(stages, ["awaiting", "running", "pending", "held"])

    def test_awaiting_verdict_is_the_drafts_event(self):
        state = {"awaiting": [f"{REPO}#1"], "reviewed": {f"{REPO}#1": {"head": SHA_A, "draft": "/d/x.md"}}}
        row = reviews.build_rows(state, lambda _path: DRAFT_TWO_INLINE)[0]
        self.assertEqual(row["verdict"], "REQUEST_CHANGES")

    def test_held_verdict_is_the_decision_posted_not_the_drafts_event(self):
        state = {
            "held": {f"{REPO}#1": {"decision": "approve", "head": SHA_A}},
            "reviewed": {f"{REPO}#1": {"head": SHA_A, "draft": "/d/x.md"}},
        }
        row = reviews.build_rows(state, lambda _path: DRAFT_TWO_INLINE)[0]
        self.assertEqual(row["verdict"], "APPROVE")

    def test_draft_is_exposed_by_bare_name_only(self):
        state = {"awaiting": [f"{REPO}#1"], "reviewed": {f"{REPO}#1": {"draft": "/Users/someone/drafts/x.md"}}}
        row = reviews.build_rows(state, no_draft)[0]
        self.assertEqual(row["draft"], "x.md")


class PrUrlTest(unittest.TestCase):
    def test_uses_the_configured_host(self):
        self.assertEqual(reviews.pr_url(f"{REPO}#5", HOST), f"{HOST}/{REPO}/pull/5")

    def test_a_key_that_is_not_a_numbered_pr_has_no_url(self):
        self.assertIsNone(reviews.pr_url(f"{REPO}#12-stack", HOST))


class SafeReviewUrlTest(unittest.TestCase):
    def test_an_https_link_on_the_host_is_kept(self):
        url = f"{HOST}/{REPO}/pull/5#pullrequestreview-1"
        self.assertEqual(reviews.safe_review_url(url, HOST), url)

    def test_a_script_link_is_dropped(self):
        self.assertIsNone(reviews.safe_review_url("javascript:alert(1)", HOST))

    def test_a_link_to_another_host_is_dropped(self):
        self.assertIsNone(reviews.safe_review_url(f"https://elsewhere.example/{REPO}/pull/5", HOST))

    def test_a_plain_http_link_is_dropped(self):
        self.assertIsNone(reviews.safe_review_url(f"http://git.example.com/{REPO}/pull/5", HOST))

    def test_a_non_string_is_dropped(self):
        self.assertIsNone(reviews.safe_review_url(["x"], HOST))

    def test_build_rows_drops_an_unsafe_review_url(self):
        state = {"held": {f"{REPO}#1": {"decision": "approve"}},
                 "reviewed": {f"{REPO}#1": {"review_url": "javascript:alert(1)"}}}
        row = reviews.build_rows(state, no_draft, HOST)[0]
        self.assertIsNone(row["review_url"])


class InvestigationsTest(unittest.TestCase):
    def setUp(self):
        self.state = {"investigations": {
            f"{REPO}#7-stack": {"session": "s1", "title": "older", "at": "2026-01-01T00:00:00Z",
                                "report": "/Users/someone/drafts/a.report.md"},
            f"{REPO}#8-stack": {"session": "s2", "title": "newer", "at": "2026-02-01T00:00:00Z"},
        }}

    def test_newest_comes_first(self):
        titles = [item["title"] for item in reviews.investigations(self.state)]
        self.assertEqual(titles, ["newer", "older"])

    def test_report_is_exposed_by_bare_name_only(self):
        older = reviews.investigations(self.state)[1]
        self.assertEqual(older["report"], "a.report.md")

    def test_snapshot_carries_them(self):
        data = reviews.snapshot(self.state, "now", no_draft, HOST)
        self.assertEqual(len(data["investigations"]), 2)

    def test_investigations_are_not_open_rows(self):
        data = reviews.snapshot(self.state, "now", no_draft, HOST)
        self.assertEqual(data["rows"], [])


class SnapshotTest(unittest.TestCase):
    def test_past_reviews_leave_out_open_prs(self):
        state = {
            "held": {f"{REPO}#1": {"decision": "comment", "head": SHA_A}},
            "reviewed": {f"{REPO}#1": {}, f"{REPO}#9": {"posted": "2026-01-01T00:00:00Z", "decision": "approve"}},
        }
        past = reviews.snapshot(state, "now", no_draft)["past"]
        self.assertEqual([item["key"] for item in past], [f"{REPO}#9"])


if __name__ == "__main__":
    unittest.main()
