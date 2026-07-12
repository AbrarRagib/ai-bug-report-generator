"""Export a BugReport to Markdown, JSON, or a ready-to-paste GitHub issue."""
from __future__ import annotations

import json

from .models import BugReport

_SEVERITY_EMOJI = {
    "Critical": "🔴",
    "High": "🟠",
    "Medium": "🟡",
    "Low": "🟢",
}


def to_json(report: BugReport, indent: int = 2) -> str:
    return json.dumps(report.to_dict(), indent=indent)


def to_markdown(report: BugReport) -> str:
    steps = "\n".join(f"{i}. {s}" for i, s in enumerate(report.steps_to_reproduce, 1))
    emoji = _SEVERITY_EMOJI.get(report.severity.value, "")
    lines = [
        f"# 🐞 {report.title}",
        "",
        f"**Severity:** {emoji} {report.severity.value}",
        f"**Environment:** {report.environment}",
        "",
        "## Steps to reproduce",
        steps or "_Not specified._",
        "",
        "## Expected result",
        report.expected_result or "_Not specified._",
        "",
        "## Actual result",
        report.actual_result or "_Not specified._",
    ]
    if report.additional_notes:
        lines += ["", "## Additional notes", report.additional_notes]
    return "\n".join(lines).rstrip() + "\n"


def to_github_issue(report: BugReport) -> str:
    """Markdown body plus suggested labels for a GitHub issue."""
    body = to_markdown(report)
    label = report.severity.value.lower()
    footer = f"\n---\n_Suggested labels:_ `bug`, `severity:{label}`\n"
    return body + footer


EXPORTERS = {
    "markdown": to_markdown,
    "md": to_markdown,
    "json": to_json,
    "github": to_github_issue,
}


def export(report: BugReport, fmt: str) -> str:
    fmt = fmt.lower()
    if fmt not in EXPORTERS:
        raise ValueError(f"Unknown format '{fmt}'. Choose: {', '.join(sorted(EXPORTERS))}")
    return EXPORTERS[fmt](report)
