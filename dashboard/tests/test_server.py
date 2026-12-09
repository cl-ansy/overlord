import os
import sqlite3
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import server  # noqa: E402

PORT = 8787


class HostAllowedTest(unittest.TestCase):
    def test_the_dashboards_own_address_is_allowed(self):
        self.assertTrue(server.host_allowed(f"localhost:{PORT}", PORT))

    def test_a_rebound_name_is_refused(self):
        self.assertFalse(server.host_allowed(f"attacker.example:{PORT}", PORT))

    def test_another_port_is_refused(self):
        self.assertFalse(server.host_allowed("127.0.0.1:9999", PORT))

    def test_a_missing_host_is_refused(self):
        self.assertFalse(server.host_allowed(None, PORT))


class LoadEnvTest(unittest.TestCase):
    def test_comments_and_blank_lines_are_skipped(self):
        with tempfile.TemporaryDirectory() as root:
            path = os.path.join(root, "env")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write("# a comment\n\nGITHUB_HOST = https://github.example.com\nPORT=9000\n")
            self.assertEqual(server.load_env(path), {"GITHUB_HOST": "https://github.example.com", "PORT": "9000"})

    def test_a_missing_file_gives_no_settings(self):
        self.assertEqual(server.load_env("/nonexistent/env"), {})


class FakeWorkflow:
    id = "fake"

    def __init__(self, result):
        self.result = result

    def load(self):
        if isinstance(self.result, Exception):
            raise self.result
        return self.result


class ReadStateTest(unittest.TestCase):
    def test_a_good_read_has_no_error(self):
        self.assertEqual(server.read_state(FakeWorkflow({"n": 1})), ({"n": 1}, None))

    def test_a_database_error_gives_no_state_and_says_why(self):
        state, error = server.read_state(FakeWorkflow(sqlite3.DatabaseError("file is not a database")))

        self.assertEqual((state, error), (None, "cannot read state: file is not a database"))


class SafeFilePathTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.drafts = os.path.join(self.tmp.name, "drafts")
        os.mkdir(self.drafts)
        with open(os.path.join(self.drafts, "ok.md"), "w") as handle:
            handle.write("draft")
        with open(os.path.join(self.tmp.name, "secret.md"), "w") as handle:
            handle.write("secret")

    def test_a_draft_in_the_folder_resolves(self):
        self.assertEqual(server.safe_file_path(self.drafts, "ok.md"), os.path.realpath(os.path.join(self.drafts, "ok.md")))

    def test_a_parent_path_is_refused(self):
        self.assertIsNone(server.safe_file_path(self.drafts, "../secret.md"))

    def test_a_symlink_out_of_the_folder_is_refused(self):
        os.symlink(os.path.join(self.tmp.name, "secret.md"), os.path.join(self.drafts, "link.md"))
        self.assertIsNone(server.safe_file_path(self.drafts, "link.md"))

    def test_a_non_markdown_file_is_refused(self):
        with open(os.path.join(self.drafts, "state.json"), "w") as handle:
            handle.write("{}")
        self.assertIsNone(server.safe_file_path(self.drafts, "state.json"))

    def test_a_missing_file_is_refused(self):
        self.assertIsNone(server.safe_file_path(self.drafts, "nope.md"))


if __name__ == "__main__":
    unittest.main()
