import tempfile
import unittest
from pathlib import Path

from bot.rules import AUTO_FIX, HUMAN_REVIEW, RULES
from bot.triage import triage


def make_report(check_ids, tf_file):
    findings = [
        {"check_id": c, "resource": "example", "file_abs_path": str(tf_file)}
        for c in check_ids
    ]
    return {"results": {"failed_checks": findings}}


class TriageTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.tf_file = self.folder / "main.tf"
        self.tf_file.write_text("# no website here\n", encoding="utf-8")

    def decisions(self, check_ids):
        report = make_report(check_ids, self.tf_file)
        return [r["decision"] for r in triage(report)]

    def test_split_is_3_and_18(self):
        result = self.decisions(RULES)
        self.assertEqual(result.count(AUTO_FIX), 3)
        self.assertEqual(result.count(HUMAN_REVIEW), 18)

    def test_unknown_check_goes_to_a_person(self):
        self.assertEqual(self.decisions(["CKV_NEW_1"]), [HUMAN_REVIEW])

    def test_website_goes_to_a_person(self):
        website = self.folder / "website.tf"
        website.write_text(
            'resource "aws_s3_bucket_website_configuration" "site" {}\n',
            encoding="utf-8",
        )
        result = self.decisions(["CKV_AWS_20", "CKV2_AWS_6"])
        self.assertEqual(result, [HUMAN_REVIEW, HUMAN_REVIEW])


if __name__ == "__main__":
    unittest.main()