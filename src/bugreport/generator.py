"""Orchestrates turning raw notes into a validated BugReport."""
from __future__ import annotations

from typing import Optional

from .llm import LLMClient
from .models import BugReport, Severity


class BugReportGenerator:
    def __init__(self, client: Optional[LLMClient] = None):
        self.client = client or LLMClient()

    @property
    def mode(self) -> str:
        return "live (Anthropic API)" if self.client.is_live else "offline (heuristic parser)"

    def generate(self, raw_notes: str) -> BugReport:
        raw_notes = (raw_notes or "").strip()
        if not raw_notes:
            raise ValueError("Bug notes must not be empty.")

        data = self.client.structure(raw_notes)
        return self._coerce(data)

    @staticmethod
    def _coerce(data: dict) -> BugReport:
        severity = _safe_severity(data.get("severity"))
        steps = data.get("steps_to_reproduce") or []
        if isinstance(steps, str):
            steps = [s.strip() for s in steps.splitlines() if s.strip()]
        return BugReport(
            title=str(data.get("title", "Unspecified bug")).strip(),
            severity=severity,
            environment=str(data.get("environment", "Not specified")).strip(),
            steps_to_reproduce=[str(s).strip() for s in steps],
            expected_result=str(data.get("expected_result", "")).strip(),
            actual_result=str(data.get("actual_result", "")).strip(),
            additional_notes=str(data.get("additional_notes", "")).strip(),
        )


def _safe_severity(value) -> Severity:
    if value is None:
        return Severity.MEDIUM
    text = str(value).strip().lower()
    for member in Severity:
        if member.value.lower() == text:
            return member
    return Severity.MEDIUM
