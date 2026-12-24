"""Offline analytics entry point."""
import argparse
import json
from pathlib import Path
from .analytics import analyze, read_days
from .report import render_html
from .wellness import read_wellness, evaluate_wellness


def main(argv=None):
    parser = argparse.ArgumentParser(description="Evolution Performance")
    parser.add_argument("csv", nargs="?", help="Optional daily cycling metrics CSV")
    parser.add_argument("--wellness", help="Optional local wellness JSON (see schemas/wellness-v1.schema.json)")
    parser.add_argument("--format", choices=["json", "html"], default="json")
    parser.add_argument("--output", "-o", help="Optional output file")
    args = parser.parse_args(argv)
    try:
        if not args.csv and not args.wellness:
            raise ValueError("Provide a cycling CSV, --wellness JSON, or both")
        report = analyze(read_days(args.csv)) if args.csv else {}
        if args.wellness:
            report["wellness"] = evaluate_wellness(read_wellness(args.wellness))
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
