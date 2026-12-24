# Evolution Performance

An offline, privacy-first cycling and fitness analytics prototype. It converts daily training and recovery measurements into a clear, reproducible report with personal-baseline comparisons. It is an original starter implementation, not a previously operating product.

## Try it

Requires Python 3.10+; no third-party packages, credentials or network calls.

```sh
python3 -m performance_lab data/demo.csv --format html --output outputs/report.html
python3 -m performance_lab data/demo.csv --output outputs/report.json
python3 -m unittest discover -s tests -v
```

Open the generated HTML report locally in your browser. It is responsive and standalone.

## Data model

The six metrics and date column are required in the CSV, but individual measurement values may be blank. A genuine zero is not the same as a missing value. All sample records are **synthetic**. Dates must be unique ISO dates (YYYY-MM-DD). Values must be finite and in the supported ranges below.

| Column | Unit | Supported range |
|---|---:|---:|
| date | ISO date | unique |
| sleep_hours | hours | 0–24 |
| hrv_ms | milliseconds | 1–300 |
| resting_hr_bpm | bpm | 20–220 |
| training_load | arbitrary device load units | 0–5,000 |
| vo2max | ml/kg/min | 5–100 |
| ftp_w | watts | 1–2,000 |

One athlete, one daily record and a consistent measurement source are assumed. Training-load scores from different vendors may not be directly comparable. VO₂ max and FTP are often sparse observations; blank cells are expected.

## Explainable methods

- **Readiness score:** personal baseline averages over the 14 calendar days preceding the latest record. Each component requires at least seven actual observations. The component score is clamped to 0–100, starting at 75 and adjusted by the percentage difference from baseline. Resting HR is inverted. Final weighted score: sleep 40%, HRV 35%, resting HR 25%. Withhold the score if any component is unavailable. This is intentionally a transparent heuristic, not a proprietary Garmin metric.
- **Training load:** average daily load over the last seven calendar days compared with an independent preceding 28-day period. The ratio requires all seven recent and at least 21 previous measured days; it is descriptive and not an injury predictor.
- **VO₂ max and FTP:** compare the latest measured value with the oldest available reference measurement 7–35 days earlier. Report dates, absolute and relative changes; never estimate unmeasured values.
- **Recommendations:** conservative, auditable rules prioritize missing-data collection, then recovery if score <65, then consolidation if load ratio >1.35, otherwise follow planned training. These experimental thresholds are not clinical thresholds.

The report includes the exact measurements, personal baselines and reasons behind the result. It is **not medical advice** and should not replace a clinician's or coach's judgment.

## Privacy

No Garmin credentials, real health data, API keys or device identifiers are included. Keep personal exports under `data/private/` (ignored by Git), and keep generated reports in `outputs/` (also ignored). The program does not transmit data or use cloud services. Inspect any files before sharing externally.

## Next milestones

1. Document and validate a manual Garmin CSV mapping against synthetic fixtures.
2. Add weekly, monthly and yearly comparisons, with uncertainty estimates and completeness indicators.
3. Evaluate correlations on sufficient historical data, with lag checks and safeguards against causal claims.
4. Introduce a personal coaching preferences model and track recommendation outcomes against baselines.
5. Provide automated regression tests and build a privacy-first local dashboard with explicit opt-in for any future external integrations.

## Project status

Version 0.1: import, analytics, transparent recommendations, offline visual and JSON reporting, synthetic fixture, tests. No live Garmin integration; no claim that physiological thresholds or predictions have been clinically validated.

## Contributing

Ideas, reproducible bug reports, experimental results and pull requests are welcome. Please use synthetic or appropriately authorized data, and explain the test evidence and limitations of changes. This is an early research project; no permissive redistribution license is granted at this stage.
