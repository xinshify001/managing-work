import json
import os
import tempfile
import unittest

import issue_batch


class IssueBatchTests(unittest.TestCase):
    def test_load_issues_from_csv(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", newline="", delete=False) as handle:
            handle.write('title,body,labels\n"First Issue","Hello world","bug,needs-triage"\n')
            temp_path = handle.name

        try:
            rows = issue_batch.load_issue_rows(temp_path)
            self.assertEqual(rows[0]["title"], "First Issue")
            self.assertEqual(rows[0]["body"], "Hello world")
            self.assertEqual(rows[0]["labels"], "bug,needs-triage")
        finally:
            os.unlink(temp_path)

    def test_load_issues_from_json(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as handle:
            json.dump([{"title": "Good", "body": "Example", "number": "42"}], handle)
            temp_path = handle.name

        try:
            rows = issue_batch.load_issue_rows(temp_path)
            self.assertEqual(rows[0]["number"], "42")
        finally:
            os.unlink(temp_path)

    def test_build_create_command(self):
        issue = {"title": "Bad API", "body": "Fix it", "labels": "bug,infra", "assignees": "alice,bob"}
        command = issue_batch.build_gh_command("owner/repo", issue)
        self.assertEqual(command[:4], ["gh", "issue", "create", "--repo"])
        self.assertIn("--title", command)
        self.assertIn("Bad API", command)
        self.assertIn("--label", command)

    def test_build_edit_command(self):
        issue = {"number": "19", "title": "Updated issue"}
        command = issue_batch.build_gh_command("owner/repo", issue)
        self.assertEqual(command[:4], ["gh", "issue", "edit", "19"])
        self.assertIn("--title", command)
        self.assertIn("Updated issue", command)

    def test_validate_issue_rejects_missing_title(self):
        with self.assertRaises(ValueError):
            issue_batch.validate_issue({"body": "No title"})


if __name__ == "__main__":
    unittest.main()
