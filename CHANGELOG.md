# Release notes

## v0.5.0 — Wellness dashboard visual refresh

- Original vector mark, accessible icons and metric-family colors.
- Updated illustrative cover and synthetic interactive demo; no live device integration.
- Explicit rights and distribution documentation; commercial rights reserved.

## v0.4.0 — Prepare, reflect, learn (local session only)

- Capture an explicitly chosen activity and before focus/energy ratings at preparation time; optionally record completion, preparation action choice and after-ratings.
- Display paired descriptive changes; missing pairs remain unknown, no causation or clinical claims.
- Versioned standalone JSON export with schema, synthetic example, source provenance and semantic validation. No network requests or persistent browser storage; clear pending/recorded reflections locally, with separate user control over downloaded files.
- Wellness-first glance and prominent key graphs; expand raw evidence/additional graphs and cycling history without losing detail.
- 35 automated tests including actual generated-page prepare/reflect/download/clear handler smoke test against a Node DOM harness; static demo regenerated. Live browser visual and hosted CI/Pages execution not yet independently verified.

## v0.3.0 — Built for your next moment.

### Added

- Standalone and combined everyday-wellness reports with an illustrative, interactive Performance Mentor.
- Context selector for meeting, reading, social, meal and exercise, optional event duration and minutes until event, plus user-entered mood, hunger, focus and energy. Changes are local and temporary.
- Versioned wellness JSON input and repeatable synthetic fixture; explicit source category, observation date, units, uncertainty and missing input handling.
- Separate observation graphs; no imputation. Same-source-category historical medians shown only when at least three earlier observations are available.
- One conservative preparation action with its rule-based explanation; optionally use above-recent-median device stress or heart rate as descriptive context for a calm pause in selected everyday activities; no automated emotion detection, medical diagnosis, causal claim or medication recommendations.
- Reproducible static demo at `docs/demo/index.html`, ready to serve as a GitHub Pages site; the repository owner still needs to configure Pages.
- Preserve fully working cycling CSV analysis and weekly/monthly/yearly reports.

### Validation

29 automated tests, including Python/JavaScript preparation parity, generated form submit-handler smoke test, missing-data/provenance cases, and CLI report generation. Static demo regeneration is checked by the CI configuration. Live browser visual verification and hosted CI/Pages deployment are not yet confirmed.

## v0.2.0

Calendar aggregation, measured-day counts, partial-period indicator, expanded synthetic data, contributor guide and CI configuration.

## v0.1.0

Original offline cycling/training prototype, synthetic CSV import, deterministic analytics and HTML/JSON reports.
