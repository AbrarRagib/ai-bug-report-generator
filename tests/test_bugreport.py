"""Tests for the bug report generator (offline mode — no API key needed)."""
import json

import pytest

from bugreport import BugReportGenerator, Severity
from bugreport.exporters import export, to_github_issue, to_json, to_markdown
from bugreport.llm import LLMClient

MESSY_NOTES = (
    "login page totally broken on chrome mobile staging. "
    "1. go to /login\n2. enter email and password\n3. click log in\n"
    "nothing happens, just spins. expected: should go to dashboard. "
    "actual: stuck on spinner forever. v2.3.1"
)


@pytest.fixture()
def generator():
    return BugReportGenerator(LLMClient(api_key=None))


def test_generates_report(generator):
    report = generator.generate(MESSY_NOTES)
    assert report.title
    assert isinstance(report.severity, Severity)


def test_extracts_numbered_steps(generator):
    report = generator.generate(MESSY_NOTES)
    assert len(report.steps_to_reproduce) == 3
    assert report.steps_to_reproduce[0].lower().startswith("go to")


def test_detects_environment(generator):
    report = generator.generate(MESSY_NOTES)
    env = report.environment.lower()
    assert "chrome" in env
    assert "staging" in env
    assert "2.3.1" in env


def test_infers_severity_from_impact(generator):
    crash = generator.generate("app crashes when I open settings, total blocker")
    assert crash.severity == Severity.CRITICAL
    typo = generator.generate("tiny typo in the footer, cosmetic only")
    assert typo.severity == Severity.LOW


def test_extracts_expected_and_actual(generator):
    report = generator.generate(MESSY_NOTES)
    assert "dashboard" in report.expected_result.lower()
    assert report.actual_result


def test_empty_notes_raises(generator):
    with pytest.raises(ValueError):
        generator.generate("   ")


def test_markdown_export(generator):
    report = generator.generate(MESSY_NOTES)
    md = to_markdown(report)
    assert md.startswith("# 🐞")
    assert "Steps to reproduce" in md


def test_github_export_has_labels(generator):
    report = generator.generate(MESSY_NOTES)
    issue = to_github_issue(report)
    assert "severity:" in issue
    assert "`bug`" in issue


def test_json_export_roundtrip(generator):
    report = generator.generate(MESSY_NOTES)
    data = json.loads(to_json(report))
    assert data["title"] == report.title
    assert data["severity"] == report.severity.value


def test_export_rejects_unknown_format(generator):
    report = generator.generate(MESSY_NOTES)
    with pytest.raises(ValueError):
        export(report, "pdf")
