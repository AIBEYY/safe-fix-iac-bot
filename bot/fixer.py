"""Apply the safe fixes to Terraform files and show exactly what changed."""

import argparse
import difflib
import json
import re
from collections import defaultdict
from pathlib import Path

from bot.rules import AUTO_FIX
from bot.triage import triage

VERSIONING = """
# Added by safe-fix-iac-bot (CKV_AWS_21)
resource "aws_s3_bucket_versioning" "BUCKET_versioning" {
  bucket = aws_s3_bucket.BUCKET.id

  versioning_configuration {
    status = "Enabled"
  }
}
"""

PUBLIC_ACCESS_BLOCK = """
# Added by safe-fix-iac-bot (CKV2_AWS_6)
resource "aws_s3_bucket_public_access_block" "BUCKET_pab" {
  bucket = aws_s3_bucket.BUCKET.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}
"""


def find_blocks(text, resource_type, bucket):
    """Return the resource blocks of this type that point at this bucket."""
    pattern = re.compile(
        rf'resource "{resource_type}" "[^"]+" \{{.*?^\}}',
        re.DOTALL | re.MULTILINE,
    )
    return [
        m for m in pattern.finditer(text)
        if f"aws_s3_bucket.{bucket}." in m.group(0)
    ]


def add_block(text, snippet, bucket):
    return text.rstrip() + "\n" + snippet.replace("BUCKET", bucket)


def add_versioning(text, bucket):
    if find_blocks(text, "aws_s3_bucket_versioning", bucket):
        return text
    return add_block(text, VERSIONING, bucket)


def add_public_access_block(text, bucket):
    if find_blocks(text, "aws_s3_bucket_public_access_block", bucket):
        return text
    return add_block(text, PUBLIC_ACCESS_BLOCK, bucket)


def fix_public_acl(text, bucket):
    for match in reversed(find_blocks(text, "aws_s3_bucket_acl", bucket)):
        block = re.sub(r'"public-read(?:-write)?"', '"private"', match.group(0))
        text = text[: match.start()] + block + text[match.end():]
    return text


FIXES = {
    "CKV_AWS_21": add_versioning,
    "CKV_AWS_20": fix_public_acl,
    "CKV2_AWS_6": add_public_access_block,
}


def fix_file(path, findings):
    """Return the file text before and after the fixes."""
    old = Path(path).read_text(encoding="utf-8")
    new = old
    for finding in findings:
        fix = FIXES.get(finding["check_id"])
        resource_type, _, name = finding["resource"].partition(".")
        if fix and resource_type == "aws_s3_bucket":
            new = fix(new, name)
    return old, new


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("report", help="Checkov JSON report")
    parser.add_argument("--apply", action="store_true", help="write the changes")
    args = parser.parse_args()

    report = json.loads(Path(args.report).read_text(encoding="utf-8"))
    by_file = defaultdict(list)
    for result in triage(report):
        if result["decision"] == AUTO_FIX:
            by_file[result["file"]].append(result)

    for path, findings in by_file.items():
        old, new = fix_file(path, findings)
        if old == new:
            print(f"No changes needed in {path}")
            continue
        print(f"\nFile: {path}\n")
        diff = difflib.unified_diff(
            old.splitlines(), new.splitlines(), "before", "after", lineterm=""
        )
        print("\n".join(diff))
        if args.apply:
            Path(path).write_text(new, encoding="utf-8")
            print("\nChanges written.")
        else:
            print("\nDry run: nothing was changed. Add --apply to write it.")


if __name__ == "__main__":
    main()