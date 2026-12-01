import tempfile
import unittest
from pathlib import Path

from bot.report import build_report, cell


class ReportTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.tf = Path(folder.name) / "main.tf"
        self.tf.write_text("# nothing here\n", encoding="utf-8")

    def make_report(self):
        findings = [
            {
                "check_id": "CKV_AWS_21",
                "resource": "aws_s3_bucket.b",
                "check_name": "Versioning",
                "file_abs_path": str(self.tf),
            },
            {
                "check_id": "CKV_AWS_24",
                "resource": "aws_security_group.sg",
                "check_name": "No SSH | open",
                "file_abs_path": str(self.tf),
            },
        ]
        return {"results": {"failed_checks": findings}}

    def test_only_human_review_items_are_listed(self):
        text = build_report(self.make_report())
        self.assertIn("CKV_AWS_24", text)
        self.assertNotIn("CKV_AWS_21", text)

    def test_summary_counts(self):
        text = build_report(self.make_report())
        self.assertIn("Safe to auto-fix: 1", text)
        self.assertIn("Needs a person: 1", text)

    def test_pipe_in_a_name_does_not_break_the_table(self):
        text = build_report(self.make_report())
        self.assertIn("No SSH \\| open", text)

    def test_asterisk_in_a_name_is_escaped(self):
        self.assertEqual(cell('full "*-*" access'), 'full "\\*-\\*" access')


if __name__ == "__main__":
    unittest.main()