import contextlib
import io
import json
import os
import sqlite3
import sys
import tempfile
import threading
import unittest
import unittest.mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import overlord  # noqa: E402

KEY = "acme/api#12"
URL = "https://example.com/acme/api/pull/12"
START = dict(head="abc", base="main", title="Fix it", session="review-12", worktree="/wt/12",
             draft="/d/12.md", report="/r/12.md")


class StoreCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.state = self.tmp.name
        self.review = self.open_review()

    def tearDown(self):
        self.review.store.db.close()
        self.tmp.cleanup()

    def open_review(self):
        return overlord.Review(overlord.Store(overlord.connect(self.state), overlord.REVIEW, self.state))

    def to_held(self):
        self.review.enqueue(KEY, URL)
        self.review.start(KEY, **START)
        self.review.collect(KEY, "COMMENT", None)
        return self.review.post(KEY, "COMMENT", None)


class MigrationTest(StoreCase):
    def test_reopening_keeps_the_version(self):
        self.review.store.db.close()

        db = overlord.connect(self.state)

        self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], len(overlord.MIGRATIONS))
        db.close()
        self.review = self.open_review()


class LifecycleTest(StoreCase):
    def test_full_review_ends_done(self):
        self.to_held()

        item = self.review.close(KEY, "merged")

        self.assertEqual(item["stage"], "done")

    def test_start_records_fields(self):
        self.review.enqueue(KEY, URL)

        item = self.review.start(KEY, **START)

        self.assertEqual((item["stage"], item["head"], item["session"]), ("running", "abc", "review-12"))

    def test_fail_ends_done(self):
        self.review.enqueue(KEY, URL)
        self.review.start(KEY, **START)

        item = self.review.fail(KEY, "no draft")

        self.assertEqual(item["stage"], "done")

    def test_release_clears_session_and_worktree(self):
        self.to_held()

        item = self.review.release(KEY, False, False)

        self.assertEqual((item["stage"], item["session"], item["worktree"]), ("held", None, None))

    def test_release_of_the_worktree_keeps_the_session(self):
        self.to_held()

        item = self.review.release(KEY, False, True)

        self.assertEqual((item["session"], item["worktree"]), ("review-12", None))

    def test_a_pending_pr_can_be_skipped(self):
        self.review.enqueue(KEY, URL)

        self.assertEqual(self.review.skip(KEY)["outcome"], "skipped")

    def test_skip_records_the_outcome(self):
        self.to_held()

        item = self.review.skip(KEY)

        self.assertEqual((item["stage"], item["outcome"]), ("done", "skipped"))

    def test_post_records_when(self):
        item = self.to_held()

        self.assertIsNotNone(item["posted"])

    def test_enqueue_after_done_clears_the_last_review(self):
        self.to_held()
        self.review.skip(KEY)

        item = self.review.enqueue(KEY, URL)

        self.assertEqual((item["stage"], item["verdict"], item["outcome"], item["posted"]),
                         ("pending", None, None, None))


class RefusalTest(StoreCase):
    def test_collect_before_start_names_the_stage(self):
        self.review.enqueue(KEY, URL)

        with self.assertRaisesRegex(overlord.StateError, "needs .* running; it is pending"):
            self.review.collect(KEY, "COMMENT", None)

    def test_untracked_item_is_refused(self):
        with self.assertRaisesRegex(overlord.StateError, "not tracked"):
            self.review.note(KEY, "hi")

    def test_unknown_event_lists_the_valid_ones(self):
        self.review.enqueue(KEY, URL)
        self.review.start(KEY, **START)

        with self.assertRaisesRegex(overlord.StateError, "APPROVE, COMMENT, REQUEST_CHANGES"):
            self.review.collect(KEY, "LGTM", None)

    def test_unknown_close_outcome_is_refused(self):
        self.to_held()

        with self.assertRaisesRegex(overlord.StateError, "merged, closed"):
            self.review.close(KEY, "gone")

    def test_refused_command_changes_nothing(self):
        self.review.enqueue(KEY, URL)

        with contextlib.suppress(overlord.StateError):
            self.review.post(KEY, "COMMENT", None)

        self.assertEqual(self.review.item(KEY)["stage"], "pending")


class RereviewTest(StoreCase):
    def test_held_with_new_head_continues_in_the_pane(self):
        self.to_held()

        item = self.review.rereview(KEY, "def", "/d/12b.md", "/r/12b.md")

        self.assertEqual((item["stage"], item["head"], item["session"]), ("running", "def", "review-12"))

    def test_a_running_pr_goes_back_to_pending(self):
        self.review.enqueue(KEY, URL)
        self.review.start(KEY, **START)

        self.assertEqual(self.review.rereview(KEY, None, None, None)["stage"], "pending")

    def test_a_pending_pr_is_refused(self):
        self.review.enqueue(KEY, URL)

        with self.assertRaisesRegex(overlord.StateError, "it is pending"):
            self.review.rereview(KEY, None, None, None)

    def test_without_head_goes_back_to_pending(self):
        self.to_held()

        item = self.review.rereview(KEY, None, None, None)

        self.assertEqual((item["stage"], item["session"]), ("pending", None))


class ShowTest(StoreCase):
    def test_hides_done_unless_asked(self):
        self.to_held()
        self.review.skip(KEY)

        self.assertEqual((self.review.show(False).get("done"), len(self.review.show(True)["done"])), (None, 1))

    def test_includes_meta(self):
        self.review.store.set_meta("gh_login", "me")

        self.assertEqual(self.review.show(False)["meta"], {"gh_login": "me"})


class EventTest(StoreCase):
    def test_export_matches_the_events_table(self):
        self.to_held()
        self.review.note(KEY, "looked fine")

        with open(os.path.join(self.state, "review", overlord.EXPORT_NAME)) as handle:
            exported = [json.loads(line)["kind"] for line in handle]
        logged = [row[0] for row in self.review.store.db.execute("SELECT kind FROM events ORDER BY id")]

        self.assertEqual(exported, logged)

    def test_get_returns_newest_events_first(self):
        self.to_held()

        kinds = [event["kind"] for event in self.review.get(KEY, 2)["events"]]

        self.assertEqual(kinds, ["post", "collect"])


class ConcurrencyTest(StoreCase):
    def test_parallel_writers_all_land(self):
        writers = 8
        errors = []

        def write(index):
            try:
                review = self.open_review()
                review.enqueue(f"acme/api#{index}", URL)
                review.store.db.close()
            except sqlite3.Error as error:
                errors.append(error)

        threads = [threading.Thread(target=write, args=(index,)) for index in range(writers)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()

        self.assertEqual((errors, len(self.review.show(False)["pending"])), ([], writers))


class CliTest(StoreCase):
    def call(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), \
                unittest.mock.patch.object(overlord, "STATE_DIR", self.state):
            code = overlord.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_success_prints_json(self):
        code, out, _ = self.call("review", "enqueue", KEY, URL)

        self.assertEqual((code, json.loads(out)["stage"]), (0, "pending"))

    def test_refusal_exits_nonzero_with_message(self):
        code, _, err = self.call("review", "skip", KEY)

        self.assertEqual((code, err.startswith("overlord: ")), (1, True))

    def test_pane_is_stored_in_meta(self):
        self.call("review", "pane", "--session", "review", "--window-id", "w1", "--agent-session-id", "a1")

        self.assertEqual(self.review.store.meta()["pane"]["window_id"], "w1")

if __name__ == "__main__":
    unittest.main()
