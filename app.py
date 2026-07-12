"""Streamlit UI for the AI Bug Report Generator.

Run with:  streamlit run app.py
"""
from __future__ import annotations

import streamlit as st

from bugreport.exporters import to_github_issue, to_json, to_markdown
from bugreport.generator import BugReportGenerator
from bugreport.llm import LLMClient

st.set_page_config(page_title="AI Bug Report Generator", page_icon="🐞", layout="centered")

st.title("🐞 AI Bug Report Generator")
st.caption("Paste messy notes or a screenshot description — get a clean, structured bug report.")

client = LLMClient()
mode = "🟢 Live (Anthropic API)" if client.is_live else "🟡 Offline (heuristic parser)"
st.info(f"Mode: {mode}")

example = (
    "login page totally broken on chrome mobile staging. "
    "i go to /login, type my email and password, click log in and nothing happens, "
    "just spins forever. should take me to dashboard. tried twice. v2.3.1"
)
raw = st.text_area("Raw bug notes", value=example, height=160)

if st.button("Generate report", type="primary"):
    if not raw.strip():
        st.error("Please enter some notes.")
    else:
        report = BugReportGenerator(client).generate(raw)
        st.success(f"Report generated · Severity: {report.severity.value}")
        st.markdown(to_markdown(report))

        st.divider()
        c1, c2, c3 = st.columns(3)
        c1.download_button("⬇️ Markdown", to_markdown(report), "bug_report.md")
        c2.download_button("⬇️ GitHub issue", to_github_issue(report), "bug_issue.md")
        c3.download_button("⬇️ JSON", to_json(report), "bug_report.json")
