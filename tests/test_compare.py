import unittest

from bot.compare import compare


def report(*pairs):
    return {
        "results": {
            "failed_checks": [{"check_id": c, "resource": r} for c, r in pairs]
        }
    }


class CompareTest(unittest.TestCase):
    def test_fixed_findings_are_listed(self):
        result = compare(report(("A", "r1"), ("B", "r2")), report(("B", "r2")))
        self.assertEqual(result["fixed"], [("A", "r1")])
        self.assertEqual(result["new"], [])

    def test_new_findings_are_detected(self):
        result = compare(report(("A", "r1")), report(("A", "r1"), ("C", "r3")))
        self.assertEqual(result["new"], [("C", "r3")])

    def test_counts(self):
        result = compare(report(("A", "r1"), ("B", "r2")), report(("B", "r2")))
        self.assertEqual((result["before"], result["after"]), (2, 1))


if __name__ == "__main__":
    unittest.main()