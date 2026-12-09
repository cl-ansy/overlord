import os
import sys
import tempfile
import unittest
from types import SimpleNamespace

DASHBOARD_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, DASHBOARD_DIR)
sys.path.insert(0, os.path.dirname(DASHBOARD_DIR))

import overlord  # noqa: E402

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


def item(number, stage, **fields):
    return {"key": f"{REPO}#{number}", "stage": stage, "updated": "2026-01-01T00:00:00Z", **fields}


def state_of(*items):
    return {"meta": {}, "items": list(items)}


class BuildRowsTest(unittest.TestCase):
    def test_stages_come_out_in_report_order(self):
        state = state_of(item(4, "held"), item(3, "pending"), item(2, "running"), item(1, "awaiting"))

        stages = [row["stage"] for row in reviews.build_rows(state, no_draft)]

        self.assertEqual(stages, ["awaiting", "running", "pending", "held"])

    def test_awaiting_without_a_recorded_verdict_shows_the_drafts_event(self):
        state = state_of(item(1, "awaiting", draft="/d/x.md"))

        row = reviews.build_rows(state, lambda _path: DRAFT_TWO_INLINE)[0]

        self.assertEqual(row["verdict"], "REQUEST_CHANGES")

    def test_held_verdict_is_the_event_posted_not_the_drafts(self):
        state = state_of(item(1, "held", verdict="APPROVE", draft="/d/x.md"))

        row = reviews.build_rows(state, lambda _path: DRAFT_TWO_INLINE)[0]

        self.assertEqual(row["verdict"], "APPROVE")

    def test_draft_is_exposed_by_bare_name_only(self):
        state = state_of(item(1, "awaiting", draft="/Users/someone/drafts/x.md"))

        row = reviews.build_rows(state, no_draft)[0]

        self.assertEqual(row["draft"], "x.md")

    def test_a_base_is_shown_before_the_pr_stacked_on_it(self):
        state = state_of(item(2, "awaiting", stacked_on=f"{REPO}#3"), item(1, "awaiting"), item(3, "awaiting"))

        numbers = [row["number"] for row in reviews.build_rows(state, no_draft)]

        self.assertEqual(numbers, [1, 3, 2])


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
        state = state_of(item(1, "held", review_url="javascript:alert(1)"))
        row = reviews.build_rows(state, no_draft, HOST)[0]
        self.assertIsNone(row["review_url"])


class InvestigationsTest(unittest.TestCase):
    def setUp(self):
        self.state = state_of(
            item("7-stack", "done", outcome="investigation", session="s1", title="older",
                 report="/Users/someone/drafts/a.report.md"),
            {**item("8-stack", "done", outcome="investigation", session="s2", title="newer"),
             "updated": "2026-02-01T00:00:00Z"},
        )

    def test_newest_comes_first(self):
        titles = [entry["title"] for entry in reviews.investigations(self.state)]

        self.assertEqual(titles, ["newer", "older"])

    def test_report_is_exposed_by_bare_name_only(self):
        older = reviews.investigations(self.state)[1]

        self.assertEqual(older["report"], "a.report.md")

    def test_they_are_not_open_rows(self):
        data = reviews.snapshot(self.state, "now", no_draft, HOST)

        self.assertEqual(data["rows"], [])

    def test_they_are_not_past_reviews(self):
        data = reviews.snapshot(self.state, "now", no_draft, HOST)

        self.assertEqual(data["past"], [])


class PastReviewsTest(unittest.TestCase):
    def test_only_done_prs_are_listed(self):
        state = state_of(item(1, "held"), item(9, "done", posted="2026-01-01T00:00:00Z", verdict="APPROVE"))

        past = reviews.snapshot(state, "now", no_draft)["past"]

        self.assertEqual([entry["key"] for entry in past], [f"{REPO}#9"])

    def test_a_posted_review_closed_without_an_outcome_reads_posted(self):
        state = state_of(item(9, "done", posted="2026-01-01T00:00:00Z"))

        self.assertEqual(reviews.past_reviews(state)[0]["outcome"], "posted")


class StoreEventsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, overlord.DB_NAME)
        self.store = overlord.Store(overlord.connect(self.tmp.name), overlord.REVIEW, self.tmp.name)
        self.addCleanup(self.store.db.close)
        self.cli = overlord.Review(self.store)

    def test_no_database_is_version_zero(self):
        self.assertEqual(reviews.store_version("/nonexistent/overlord.db"), 0)

    def test_a_change_moves_the_version(self):
        before = reviews.store_version(self.path)

        self.cli.enqueue(f"{REPO}#1", "u")

        self.assertGreater(reviews.store_version(self.path), before)

    def test_the_first_change_after_a_command_is_its_outcome(self):
        self.cli.enqueue(f"{REPO}#1", "u")
        sent = "2000-01-01T00:00:00+00:00"
        self.store.db.execute("UPDATE events SET at = ?", (sent,))
        self.cli.skip(f"{REPO}#1")

        self.assertEqual(reviews.first_event_since(self.path, f"{REPO}#1", sent)["kind"], "skip")

    def test_changes_before_a_command_are_not_its_outcome(self):
        self.cli.enqueue(f"{REPO}#1", "u")

        self.assertIsNone(reviews.first_event_since(self.path, f"{REPO}#1", "2999-01-01T00:00:00+00:00"))


class LoadStateTest(unittest.TestCase):
    def test_no_database_means_nothing_tracked(self):
        self.assertEqual(reviews.load_state("/nonexistent/overlord.db"), {"meta": {}, "items": []})

    def test_reads_what_the_cli_wrote(self):
        with tempfile.TemporaryDirectory() as state_dir:
            store = overlord.Store(overlord.connect(state_dir), overlord.REVIEW, state_dir)
            overlord.Review(store).enqueue(f"{REPO}#1", "u")
            store.set_meta("pane", {"session": "reviews"})
            store.db.close()

            state = reviews.load_state(os.path.join(state_dir, overlord.DB_NAME))

        self.assertEqual((state["items"][0]["stage"], state["meta"]["pane"]), ("pending", {"session": "reviews"}))

    def test_reads_a_database_whose_side_files_are_gone(self):
        with tempfile.TemporaryDirectory() as state_dir:
            store = overlord.Store(overlord.connect(state_dir), overlord.REVIEW, state_dir)
            overlord.Review(store).enqueue(f"{REPO}#1", "u")
            store.db.close()
            path = os.path.join(state_dir, overlord.DB_NAME)
            for suffix in ("-wal", "-shm"):
                if os.path.exists(path + suffix):
                    os.remove(path + suffix)

            state = reviews.load_state(path)

        self.assertEqual(len(state["items"]), 1)


if __name__ == "__main__":
    unittest.main()
