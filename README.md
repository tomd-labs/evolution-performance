# Evolution Performance

[Evolution Performance research overview — TOMD Labs](https://tomdlabs.com/research/evolution-performance/) · [Research challenges](https://github.com/tomd-labs/evolution-performance/issues) · [Interactive wellness demo](https://tomd-labs.github.io/evolution-performance/demo/)

## Built for your next moment.

![Evolution Performance product concept: a sports watch, a phone and color-coded wellness charts](docs/assets/evolution-performance-cover.jpg)

*Illustrative product concept, not a screenshot or claim of live Garmin or Apple Health integration.*

A personal wellness mentor designed to connect body metrics, habits and how you feel with your next activity, helping you prepare for everyday life with greater energy, focus and balance.

Evolution Performance is an original, experimental offline analytics and preparation prototype. It brings together everyday wellness observations, explicit self-reports and upcoming activities without treating device readings as emotions or proof of causation. Cycling and fitness analytics remain a useful subset.

## Try it

[Open the interactive wellness demo](https://tomd-labs.github.io/evolution-performance/demo/) — synthetic data, private browser-session reflection and no live device connection. The checked-in HTML below is the source for the hosted demo.

[Static interactive demo (synthetic data only)](docs/demo/index.html). Download/open it locally, or serve the `docs/` directory as a GitHub Pages site to visit `/demo/`. It contains the local mentor form, session reflection and wellness graphs, with optional expandable cycling details. The checked-in demo is reproducible: `python3 -m scripts.generate_static_demo`.

Requires Python 3.10+; no third-party packages, credentials or network calls.

```sh
python3 -m performance_lab --wellness data/wellness_demo.json --format html --output outputs/mentor.html
python3 -m performance_lab data/long_demo.csv --wellness data/wellness_demo.json --format html --output outputs/report.html
python3 -m performance_lab data/long_demo.csv --output outputs/report.json
python3 -m unittest discover -s tests -v
```

Open the generated HTML report locally in your browser. Try the Performance Mentor first: select meeting, reading, social, meal or exercise; enter your own mood, hunger, focus and energy ratings; choose Prepare for next moment. Selections live only in the current browser view and are not automatically saved or transmitted. After an activity, optionally record your reflection or explicitly download it as local JSON. The avatar is an illustration, not a sensor, and suggestions use transparent local rules rather than a generative AI service.

The combined report preserves the cycling feature set. It is responsive, standalone and includes interactive weekly, monthly and yearly calendar panels. The long demo spans two calendar years and deliberately includes missing measurement days. Regenerate it with `python3 scripts/generate_demo.py`.

## Everyday wellness inputs (JSON)

The [versioned JSON schema](schemas/wellness-v1.schema.json) and [synthetic example](data/wellness_demo.json) document the local input contract. Regenerate the fixture with `python3 scripts/generate_wellness_demo.py`. Both the cycling and wellness demo dates/values are fictional.

| Group | Observations | Meaning |
|---|---|---|
| Body measurements | sleep hours, activity minutes, heart rate, HRV, device-specific stress score | Observed device/manual data, with explicit provenance |
| Reported state | mood, hunger, focus, energy | Explicit integer 1–5 self-ratings, never inferred from physiology |
| Habits | water volume and meal count logged | Explicitly self-reported, not hydration/nutrition diagnoses |
| Upcoming activity | meeting, reading, social, meal, exercise, optional duration/minutes until event | User-selected context and timings, never a stamina prediction |

Each observation carries numeric `value` and a `source` category; e.g.:

```json
{
  "schema_version": 1,
  "as_of": "2026-11-09",
  "daily": [
    {"date": "2026-11-09", "observations": {
      "sleep_hours": {"value": 6.4, "source": "synthetic_device"},
      "energy": {"value": 2, "source": "synthetic_self_report"}
    }}
  ],
  "upcoming": {"kind": "meeting", "duration_minutes": 45, "minutes_until": 10}
}
```

Omit unavailable observations. The runtime validates the schema, rejects nonfinite values, rejects duplicate/future dates and prevents labeling a mood/hunger/focus/energy or habit observation as a device measurement. Source labels are source *categories*, not verified device IDs; same-category comparisons are a provisional prototype convention, not proof of identical measurement conditions. The current reference day is explicit and old ratings are never carried forward.

### How the mentor works

1. Display current source values, dates and origin categories. Charts separate sources and do not interpolate missing readings.
2. When at least three prior observations exist within seven calendar days from the same source category, show the prior median and latest difference for measurement fields. Do not interpret these differences as causal or diagnostic.
3. Offer **one** low-risk preparation suggestion: context default, or a transparent adjustment based on the user's current hunger, low energy or low focus rating. When none of those applies and a device stress score or heart-rate reading exceeds its recorded recent median, suggest a calm pause for a meeting, reading or social activity. This does not establish a cause. For exercise, an above-median reading instead prompts a decision pause and does not recommend exertion in response to that reading. Optional event duration and preparation time remain user-supplied context, not a prediction of attention or endurance. These thresholds are UI heuristics, not clinical thresholds. Mood and habits are available as context but not used to invent causes.
4. Explain the basis, coverage and missing inputs. Physiological signals do not establish emotional state. A different input context can produce a different preparation suggestion.

The interactive mentor and Python JSON report use matching rules. The browser UI updates its suggestion and provenance for session selections without rewriting the original source history. There are no external requests, medical recommendations, actual food intake/hydration prediction or automated mental-state detection.

## Reflect after your next moment (v0.4)

1. Set the upcoming activity and optional timings; choose the visible focus/energy ratings (or leave them unreported).
2. Select **Prepare for next moment**. The mentor creates a single pending snapshot of these confirmed ratings, selected activity and generated preparation suggestion.
3. After the activity, optionally report completion status, whether you used the suggested action, another action or no action, and focus/energy afterward. Select **Record reflection**. A missing field remains missing.
4. Review the observed before → after change for each matched rating. Differences are descriptive (after minus before); no change is computed if one endpoint is missing. They are not improvement scores or evidence that the action caused a change.
5. Repeat if desired. Each completed reflection remains in the in-memory session only. A new preparation replaces an unfinished pending activity, not recorded reflections. **Download session JSON** is an explicit local export; **Clear session reflections** removes the pending and recorded reflections from the current page, but cannot remove files already downloaded.

No server, external requests, accounts, persistent browser storage or automatic export are used. Refreshing or closing the page discards the in-memory reflection history. The underlying synthetic observations remain visible and unchanged. The static demo can also accept genuine self-ratings as temporary entries; never commit or disclose those personal downloads.

The [feedback v1 schema](schemas/feedback-v1.schema.json) and [synthetic example export](data/feedback_demo.json) document the separate session record contract. The exported record includes the suggested action and explanation, a categorical preparation choice, explicit self-report provenance, observation date and source categories of the displayed context, completion status, and paired differences. Missing values are JSON `null`, never guessed or copied from prior ratings. `performance_lab.feedback.validate_feedback` validates the semantic arithmetic and schema constraints locally. This is a data contract and reflection loop, not a trained model, medical assessment or longitudinal memory system.

The wellness glance, mentor suggestion, reflection and key wellness trend charts appear first. Raw observations and additional charts can be expanded. Cycling-only reports keep cycling visible by default; combined reports collapse the extensive cycling data without discarding it.

## Cycling data model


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
- **Calendar views:** ISO weeks (Monday–Sunday), calendar months and calendar years. Every period reports expected days in the report extent, days with records, full calendar days and boundary-partial status. Each metric reports its measured-day count, coverage, average, min/max and latest measurement. Training load also reports its observed sum; sparse VO₂ max and FTP use their latest observed values in the HTML. Periods without records remain visible, with null measurements. No imputation or extrapolation.
- **Recommendations:** conservative, auditable rules prioritize missing-data collection, then recovery if score <65, then consolidation if load ratio >1.35, otherwise follow planned training. These experimental thresholds are not clinical thresholds.

The report includes the exact measurements, personal baselines and reasons behind the result. It is **not medical advice** and should not replace a clinician's or coach's judgment.

## Privacy

No Garmin credentials, real health data, API keys or device identifiers are included. Keep personal exports under `data/private/` (ignored by Git), and keep generated reports in `outputs/` (also ignored). The program does not transmit data or use cloud services. Inspect any files before sharing externally.

## Next milestones (planned, not implemented)

1. Validate manual import mappings with synthetic vendor-shaped fixtures, then design opt-in device integration without publishing credentials or health data.
2. Explore consent-based longitudinal check-ins with user-controlled local storage/deletion (session-only check-ins are now available), and richer habit logs such as meals, hydration timing and subjective satiety.
3. Add comparisons between periods with adequate coverage and quantify uncertainty.
4. Evaluate associations across observations and self-reports only with sufficient data, documented methods and safeguards against causal inference.
5. Build a configurable local mentor experience, with human feedback, independent expert review and evidence checks before offering more specific guidance.

## Project status

Version 0.5 public preview: refreshed wellness dashboard, original visual identity, and updated rights documentation. The separately packaged agent workflow is reserved for owner review; commercial rights remain with the rights holder. Live device integration is not implemented. Version 0.4:  session-only before/after activity reflection, explicit JSON export and deletion of in-memory records, wellness-first glance and expandable cycling. Version 0.3 introduced structured local wellness JSON, explicit self-reports and activity context; interactive illustrative mentor with one transparent preparation suggestion, provenance/uncertainty and separate observation graphs. Cycling CSV, calendar completeness and standalone reports remain available. The prototype is rule-based: no live Garmin integration, no medical diagnosis, no trained emotion inference, no medication guidance and no validated prediction of outcomes.

## Contributing

Ideas, reproducible bug reports, experimental results and pull requests are welcome. Please use synthetic or appropriately authorized data, and explain the test evidence and limitations of changes. This is an early research project; the rights holder retains all commercial rights. See [LICENSE](LICENSE) and [Rights and distribution](docs/licensing.md). No permissive redistribution license is granted.

## Contribute

See [CONTRIBUTING.md](CONTRIBUTING.md) for setup, project safeguards and suggested first issues. No real device data is needed.
