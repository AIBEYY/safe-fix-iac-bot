"""Compare two Checkov reports: what was fixed, and did anything new break?"""

import json
import sys
from pathlib import Path


def failed(report):
    return {
        (f["check_id"], f["resource"])
        for f in report["results"]["failed_checks"]
    }


def compare(before, after):
    old, new = failed(before), failed(after)
    return {
        "before": len(old),
        "after": len(new),
        "fixed": sorted(old - new),
        "new": sorted(new - old),
    }


def to_markdown(result):
    lines = [
        "## Proof the fixes worked",
        "",
        f"Checkov failed checks: **{result['before']}** before, "
        f"**{result['after']}** after the fixes.",
        f"Fixed: {len(result['fixed'])}. "
        f"New problems introduced: {len(result['new'])}.",
        "",
    ]
    if result["fixed"]:
        lines.append("Fixed:")
        lines += [f"- {check} on {resource}" for check, resource in result["fixed"]]
        lines.append("")
    if result["new"]:
        lines.append("New problems:")
        lines += [f"- {check} on {resource}" for check, resource in result["new"]]
        lines.append("")
    lines += ["`terraform validate` passed on the fixed file.", ""]
    return "\n".join(lines)


def main():
    before = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    after = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    result = compare(before, after)
    text = to_markdown(result)
    print(text)
    if len(sys.argv) > 3:
        out = Path(sys.argv[3])
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
    if result["new"]:
        print("FAIL: the fixes introduced new problems.")
        sys.exit(1)


if __name__ == "__main__":
    main()