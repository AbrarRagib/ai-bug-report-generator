"""LLM client that turns messy notes into a structured bug report.

Uses the Anthropic API when ``ANTHROPIC_API_KEY`` is set, and otherwise falls
back to a heuristic parser so the tool is fully usable with zero configuration.
"""
from __future__ import annotations

import json
import os
import re
from typing import Optional

SYSTEM_PROMPT = (
    "You are a senior QA engineer. Convert the user's raw, messy bug notes into a "
    "clean, structured bug report. Respond ONLY with a JSON object with keys: "
    "title, severity (Critical|High|Medium|Low), environment, steps_to_reproduce "
    "(array of strings), expected_result, actual_result, additional_notes. "
    "Infer a sensible severity from the impact described. No markdown, no prose."
)


class LLMClient:
    def __init__(self, model: str = "claude-sonnet-4-5", api_key: Optional[str] = None):
        self.model = model
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")

    @property
    def is_live(self) -> bool:
        return bool(self.api_key)

    def structure(self, raw_notes: str) -> dict:
        if self.is_live:
            try:
                return self._structure_with_api(raw_notes)
            except Exception:  # pragma: no cover - network/SDK issues
                return self._structure_offline(raw_notes)
        return self._structure_offline(raw_notes)

    # ------------------------------------------------------------------ #
    def _structure_with_api(self, raw_notes: str) -> dict:
        import anthropic

        client = anthropic.Anthropic(api_key=self.api_key)
        message = client.messages.create(
            model=self.model,
            max_tokens=1500,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": f"Raw notes:\n{raw_notes}"}],
        )
        text = "".join(b.text for b in message.content if b.type == "text").strip()
        text = re.sub(r"^```(?:json)?|```$", "", text, flags=re.MULTILINE).strip()
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if match:
            text = match.group(0)
        return json.loads(text)

    # ------------------------------------------------------------------ #
    # Offline heuristic parser
    # ------------------------------------------------------------------ #
    def _structure_offline(self, raw_notes: str) -> dict:
        text = raw_notes.strip()
        lines = [ln.strip(" -*•\t") for ln in text.splitlines() if ln.strip()]

        return {
            "title": self._make_title(text, lines),
            "severity": self._infer_severity(text),
            "environment": self._extract_environment(text),
            "steps_to_reproduce": self._extract_steps(text, lines),
            "expected_result": self._extract_labelled(
                text, ["expected", "should", "supposed to"]
            ),
            "actual_result": self._extract_labelled(
                text, ["actual", "instead", "but it", "results in", "happens"]
            ),
            "additional_notes": "",
        }

    @staticmethod
    def _make_title(text: str, lines: list) -> str:
        first = lines[0] if lines else text
        first = re.sub(r"(?i)^(bug|issue|title)\s*[:\-]\s*", "", first).strip()
        first = first[:80].rstrip(".")
        return first[0].upper() + first[1:] if first else "Unspecified bug"

    @staticmethod
    def _infer_severity(text: str) -> str:
        t = text.lower()
        critical = ["crash", "data loss", "corrupt", "blocker", "cannot log in",
                    "can't log in", "security", "outage", "payment fail", "500 error"]
        high = ["error", "broken", "fail", "not working", "does not work",
                "doesn't work", "exception", "freeze", "hang"]
        low = ["typo", "cosmetic", "alignment", "spacing", "color", "minor"]
        if any(k in t for k in critical):
            return "Critical"
        if any(k in t for k in low):
            return "Low"
        if any(k in t for k in high):
            return "High"
        return "Medium"

    @staticmethod
    def _extract_environment(text: str) -> str:
        found = []
        patterns = {
            "Chrome": r"chrome", "Firefox": r"firefox", "Safari": r"safari",
            "Edge": r"edge", "Windows": r"windows|win\s?1[01]", "macOS": r"mac\s?os|macos|osx",
            "Linux": r"linux|ubuntu", "Android": r"android", "iOS": r"ios|iphone|ipad",
            "Mobile": r"mobile", "Staging": r"staging", "Production": r"production|prod\b",
        }
        for label, pat in patterns.items():
            if re.search(pat, text, re.IGNORECASE):
                found.append(label)
        version = re.search(r"v?\d+\.\d+(?:\.\d+)?", text)
        if version:
            found.append(f"version {version.group(0)}")
        return ", ".join(found) if found else "Not specified"

    @staticmethod
    def _extract_steps(text: str, lines: list) -> list:
        # Find numbered items anywhere in the text, even when the first one
        # shares a line with surrounding prose (e.g. "...staging. 1. go to /login").
        # The marker must follow whitespace/start (so "2.3.1" versions don't match)
        # and the step text must start with a letter or slash.
        pattern = r"(?:(?<=\s)|^)\d{1,2}[.)]\s+([A-Za-z/][^\n]*?)(?=\s+\d{1,2}[.)]\s|\n|$)"
        numbered = [m.strip() for m in re.findall(pattern, text) if m.strip()]
        if len(numbered) >= 2:
            return numbered

        # Otherwise look for lines that begin with an action verb.
        action_verbs = ("go to", "click", "open", "navigate", "enter", "type",
                        "select", "press", "tap", "login", "log in", "submit", "scroll")
        steps = [ln for ln in lines if ln.lower().startswith(action_verbs)]
        if steps:
            return steps
        return ["Reproduction steps not clearly specified in the notes."]

    @staticmethod
    def _extract_labelled(text: str, keywords: list) -> str:
        for line in text.splitlines():
            low = line.lower()
            for kw in keywords:
                if kw in low:
                    # Return the clause after the keyword when there's a delimiter.
                    part = re.split(r"[:\-]", line, maxsplit=1)
                    cleaned = part[1].strip() if len(part) > 1 else line.strip()
                    return cleaned
        return ""
