# Contributing to Evolution Performance

Welcome! This project explores transparent everyday wellness preparation, cycling and recovery analytics while keeping athlete data local. No proprietary exports, tokens, or personal health information are needed to contribute.

## Quick start

1. Fork and clone this repository.
2. Use Python 3.10 or newer. No extra packages are required.
3. Run `python3 -m unittest discover -s tests -v`.
4. Generate an offline report: `python3 -m performance_lab data/long_demo.csv --format html -o outputs/report.html`.
5. Generate a mentor preview: `python3 -m performance_lab --wellness data/wellness_demo.json --format html -o outputs/mentor.html`.
6. Open the reports locally; verify date boundaries, coverage, source labels, and mentor form behavior. For activity feedback, Prepare, record after-ratings, download JSON explicitly and clear reflections; use synthetic values only. Verify the export with `validate_feedback` from `performance_lab.feedback`.

## Contribution principles

- Every number must be reproducible from measurements or clearly labeled as an experimental heuristic.
- Never turn missing measurements into zero or infer unobserved performance.
- Add a unit test when changing the analysis; keep the CLI working offline.
- Never commit athlete data, vendor credentials or API tokens. Build synthetic fixtures instead.
- Keep medical claims out of the project. The report is descriptive, not diagnostic.

## Good first issues

| Suggested issue | Scope | Definition of done |
|---|---|---|
| Add a wellness context fixture | Small | Provide one synthetic example with missing same-day self-report and test the uncertainty labels. |
| Explore reflection export validation | Small | Add malformed/missing synthetic export fixtures, preserving nulls and descriptive differences. |
| Improve local mentor accessibility | Small | Verify keyboard navigation and live-region status when selecting different contexts. |
| Add a CSV header error hint | Small | Distinguish missing required columns and unknown extras; add tests. |
| Add an ISO-week boundary QA fixture | Small | Include December/January crossover and leap-year tests; verify the timeline. |
| Improve keyboard navigation of calendar panels | Small | Verify focus styles and native details/summary behavior without JavaScript. |
| Add an export metadata manifest | Medium | Include version, date extent, column units and coverage in machine-readable output. |
| Add complete-period comparisons | Medium | Report change only when adequate comparable observations exist, with coverage shown. |
| Explore robust trend estimators | Medium | Compare simple and robust methods on seeded synthetic data; document limitations. |

These are suggested tasks, not claims that GitHub Issues have been opened.

## Pull requests

Describe the problem, the change, the validation commands and relevant synthetic examples. For visual changes, attach before/after screenshots using synthetic data only. Keep independent changes in separate pull requests when possible.
