"""Command-line interface for the AI bug report generator."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .exporters import export
from .generator import BugReportGenerator
from .llm import LLMClient


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bugreport",
        description="Turn messy bug notes into a clean, structured report.",
    )
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("-n", "--notes", help="Raw bug notes text.")
    source.add_argument("-f", "--file", help="Path to a file with the raw notes.")
    parser.add_argument(
        "--format",
        default="markdown",
        choices=["markdown", "md", "json", "github"],
        help="Output format (default: markdown).",
    )
    parser.add_argument("-o", "--output", help="Write output to a file instead of stdout.")
    parser.add_argument("--model", default="claude-sonnet-4-5", help="Anthropic model to use.")
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)

    raw = Path(args.file).read_text(encoding="utf-8") if args.file else args.notes

    generator = BugReportGenerator(LLMClient(model=args.model))
    print(f"[i] Generation mode: {generator.mode}", file=sys.stderr)

    report = generator.generate(raw)
    output = export(report, args.format)

    if args.output:
        Path(args.output).write_text(output, encoding="utf-8")
        print(f"[✓] Wrote bug report to {args.output}", file=sys.stderr)
    else:
        print(output)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
