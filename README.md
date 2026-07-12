<h1 align="center">🐞 AI Bug Report Generator</h1>

<p align="center">
  <b>Turn messy, half-written bug notes into a clean, structured, ready-to-file report.</b>
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/python-3.9%2B-blue">
  <img alt="CI" src="https://img.shields.io/badge/CI-GitHub%20Actions-brightgreen">
  <img alt="Tests" src="https://img.shields.io/badge/tests-pytest-0A9EDC">
  <img alt="License" src="https://img.shields.io/badge/license-MIT-green">
</p>

---

## Why this project

Bad bug reports slow everyone down: no steps, no environment, unclear severity.
This tool takes whatever a tester scribbles — even one messy paragraph — and
produces a structured report with a **title, inferred severity, environment,
numbered steps to reproduce, expected vs actual results**, and a one-click
**GitHub issue** export.

Like a good demo should, it runs with **zero setup**: no API key required. An
offline heuristic parser detects severity keywords, pulls out numbered steps,
recognises browsers/OSes/versions, and separates expected from actual. Add an
`ANTHROPIC_API_KEY` and it upgrades to full AI-powered structuring.

## ✨ Features

- **Messy notes → structured report** in one step.
- **Severity inference** from impact language (crash/blocker → Critical, typo → Low).
- **Environment detection** (Chrome, Firefox, Windows, macOS, iOS, staging/prod, versions).
- **Smart step extraction** — handles numbered lists even mixed into prose.
- **Exports:** Markdown, JSON, and a paste-ready **GitHub issue** with suggested labels.
- **CLI + Streamlit web UI.**
- **Fully tested** (`pytest`) and linted (`ruff`) with **GitHub Actions CI**.

## 🚀 Quickstart

```bash
git clone https://github.com/<your-username>/ai-bug-report-generator.git
cd ai-bug-report-generator
pip install -r requirements.txt
pip install -e .        # optional: enables the `bugreport` command

# Works with no API key (offline parser)
bugreport -f examples/messy_notes.txt --format github
```

### Web UI

```bash
streamlit run app.py
```

### Enable AI mode (optional)

```bash
export ANTHROPIC_API_KEY="sk-ant-..."
bugreport -n "checkout crashes on firefox, 500 error, order still charged" --format markdown
```

## 🖥️ Example

**Input (messy):**

```
login page totally broken on chrome mobile staging.
1. go to /login  2. enter email and password  3. click log in
nothing happens, just spins. expected: dashboard. actual: stuck forever. v2.3.1
```

**Output (structured):** a titled report tagged **Critical**, environment
`Chrome, Mobile, Staging, version 2.3.1`, three clean reproduction steps, and
separated expected/actual results — ready to paste into your tracker.

## 🧩 How it works

```
raw notes ──▶ LLMClient ──▶ structured dict ──▶ BugReportGenerator ──▶ BugReport ──▶ exporter
                 │
                 ├─ ANTHROPIC_API_KEY set? ──▶ Anthropic API
                 └─ otherwise              ──▶ offline heuristic parser
```

## ✅ Running the tests

```bash
pip install -r requirements-dev.txt
pytest -q
```

## 📁 Project structure

```
ai-bug-report-generator/
├── src/bugreport/
│   ├── models.py       # BugReport dataclass + Severity
│   ├── llm.py          # API client + offline heuristic parser
│   ├── generator.py    # orchestration & validation
│   ├── exporters.py    # markdown / json / github issue
│   └── cli.py
├── app.py              # Streamlit web UI
├── tests/
├── examples/
└── .github/workflows/
```

## 📝 License

MIT — see [LICENSE](LICENSE).
