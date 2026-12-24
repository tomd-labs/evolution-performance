"""Offline analytics entry point."""
import argparse
import json
from pathlib import Path
from .analytics import analyze, read_days
from .report import render_html


def main(argv=None):
    parser = argparse.ArgumentParser(description="Evolution Performance")
    parser.add_argument("csv", help="Daily metrics CSV")
    parser.add_argument("--format", choices=["json", "html"], default="json")
    parser.add_argument("--output", "-o", help="Optional output file")
    args = parser.parse_args(argv)
    try:
        report = analyze(read_days(args.csv))
        output = render_html(report) if args.format == "html" else json.dumps(report, indent=2)
        if args.output:
            destination = Path(args.output)
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(output, encoding="utf-8")
            print(f"Report saved: {destination}")
        else:
            print(output)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    return 0
