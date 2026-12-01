"""Sort Checkov findings into auto-fix and human review."""

import json
import sys
from pathlib import Path

from bot.rules import AUTO_FIX, HUMAN_REVIEW, RULES

# These fixes remove public access, which would break a website.
PUBLIC_ACCESS_CHECKS = {"CKV_AWS_20", "CKV2_AWS_6"}


def hosts_website(tf_file):
    """True if any Terraform file in the same folder sets up a website."""
    for path in Path(tf_file).parent.glob("*.tf"):
        text = path.read_text(encoding="utf-8")
        if "aws_s3_bucket_website_configuration" in text or "website {" in text:
            return True
    return False


def triage(report):
    """Return one result for each failed check in the report."""
    results = []
    for finding in report["results"]["failed_checks"]:
        check_id = finding["check_id"]
        decision, reason = RULES.get(
            check_id, (HUMAN_REVIEW, "No rule exists for this check.")
        )
        if check_id in PUBLIC_ACCESS_CHECKS and hosts_website(finding["file_abs_path"]):
            decision = HUMAN_REVIEW
            reason = "A website was found, so public access may be intended."
        results.append(
            {
                "check_id": check_id,
                "resource": finding["resource"],
                "file": finding["file_abs_path"],
                "decision": decision,
                "reason": reason,
            }
        )
    return results


def main():
    report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    results = triage(report)

    for decision in (AUTO_FIX, HUMAN_REVIEW):
        group = [r for r in results if r["decision"] == decision]
        print(f"\n{decision.upper()} ({len(group)})")
        for r in group:
            print(f"  {r['check_id']:<14} {r['resource']}")
            print(f"      {r['reason']}")


if __name__ == "__main__":
    main()