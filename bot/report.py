"""Write a readable report of the findings that need a person."""

import json
import sys
from collections import defaultdict
from pathlib import Path

from bot.rules import AUTO_FIX, HUMAN_REVIEW
from bot.triage import triage


def cell(text):
    """Make text safe to put inside a Markdown table cell."""
    return (
        str(text)
        .replace("|", "\\|")
        .replace("*", "\\*")
        .replace("\n", " ")
    )


def build_report(report):
    names = {
        (f["check_id"], f["resource"]): f.get("check_name", "")
        for f in report["results"]["failed_checks"]
    }
    results = triage(report)
    auto = [r for r in results if r["decision"] == AUTO_FIX]
    review = [r for r in results if r["decision"] == HUMAN_REVIEW]

    by_resource = defaultdict(list)
    for r in review:
        by_resource[r["resource"]].append(r)

    lines = [
        "# Human review report",
        "",
        f"Checkov found {len(results)} problems. "
        f"Safe to auto-fix: {len(auto)}. Needs a person: {len(review)}.",
        "",
    ]
    for resource in sorted(by_resource):
        items = sorted(by_resource[resource], key=lambda r: r["check_id"])
        lines += [
            f"## {resource} ({len(items)})",
            "",
            "| Check | Problem | Why a person must decide |",
            "|---|---|---|",
        ]
        for r in items:
            name = names.get((r["check_id"], resource), "")
            lines.append(f"| {r['check_id']} | {cell(name)} | {cell(r['reason'])} |")
        lines.append("")
    return "\n".join(lines)


def main():
    report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("reports/review-report.md")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build_report(report), encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()