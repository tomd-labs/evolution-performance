"""Deterministic trend analysis and explainable, non-medical coaching heuristics."""
from dataclasses import dataclass
from datetime import date, timedelta
from statistics import mean
import csv
import math
from pathlib import Path


METRICS = {
    "sleep_hours": (0, 24),
    "hrv_ms": (1, 300),
    "resting_hr_bpm": (20, 220),
    "training_load": (0, 5000),
    "vo2max": (5, 100),
    "ftp_w": (1, 2000),
}
READINESS_METRICS = ("sleep_hours", "hrv_ms", "resting_hr_bpm")
MIN_BASELINE_DAYS = 7
BASELINE_DAYS = 14


@dataclass(frozen=True)
class Day:
    day: date
    metrics: dict[str, float | None]


def read_days(path: str | Path) -> list[Day]:
    """Read strict daily CSV; blank metric values stay missing, never zero."""
    with open(path, newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        required = {"date", *METRICS}
        columns = set(reader.fieldnames or [])
        missing = required - columns
        if missing:
            message = "Missing required CSV columns: " + ", ".join(sorted(missing))
            # Keep accepting extra columns in otherwise valid exports.
            unknown = columns - required
            if unknown:
                message += "; unknown extra columns: " + ", ".join(sorted(unknown))
            raise ValueError(message)
        days = []
        seen = set()
        for line, row in enumerate(reader, start=2):
            try:
                stamp = date.fromisoformat(row["date"])
                if stamp in seen:
                    raise ValueError("duplicate date")
                seen.add(stamp)
                values = {}
                for metric, (low, high) in METRICS.items():
                    raw = row[metric]
                    if raw is None or not raw.strip():
                        values[metric] = None
                        continue
                    value = float(raw)
                    if not math.isfinite(value) or not low <= value <= high:
                        raise ValueError(f"{metric} outside supported bounds {low}..{high}")
                    values[metric] = value
                days.append(Day(stamp, values))
            except (TypeError, ValueError) as exc:
                raise ValueError(f"CSV row {line}: {exc}") from exc
    if not days:
        raise ValueError("No daily records")
    return sorted(days, key=lambda item: item.day)


def _values(days, key):
    return [d.metrics[key] for d in days if d.metrics[key] is not None]


def _window(days, end, length):
    start = end - timedelta(days=length - 1)
    return [d for d in days if start <= d.day <= end]


def _clamp(value):
    return max(0.0, min(100.0, value))


def readiness(days):
    """A personal-baseline heuristic; current day is excluded from baseline."""
    today = days[-1]
    baseline = _window(days[:-1], today.day - timedelta(days=1), BASELINE_DAYS)
    components = []
    weights = {"sleep_hours": 0.4, "hrv_ms": 0.35, "resting_hr_bpm": 0.25}
    for key in READINESS_METRICS:
        values = _values(baseline, key)
        current = today.metrics[key]
        if current is None or len(values) < MIN_BASELINE_DAYS:
            components.append({"metric": key, "current": current, "baseline": None,
                               "score": None, "days": len(values)})
            continue
        avg = mean(values)
        if avg <= 0:
            components.append({"metric": key, "current": current, "baseline": avg,
                               "score": None, "days": len(values)})
            continue
        relative = (current - avg) / avg
        if key == "resting_hr_bpm":
            relative = -relative
        score = _clamp(75 + relative * 100)
        components.append({"metric": key, "current": current, "baseline": round(avg, 2),
                           "score": round(score, 1), "days": len(values)})
    complete = [c for c in components if c["score"] is not None]
    result = None
    if len(complete) == len(READINESS_METRICS):
        result = round(sum(c["score"] * weights[c["metric"]] for c in complete), 1)
    return {"score": result, "scale": "0–100 (heuristic)", "components": components,
            "baseline_days": BASELINE_DAYS, "min_measured_baseline_days": MIN_BASELINE_DAYS}


def load_context(days):
    """Compare 7-day daily mean with preceding 28-day daily mean, non-overlapping."""
    end = days[-1].day
    recent = _window(days, end, 7)
    previous = _window(days, end - timedelta(days=7), 28)
    a = _values(recent, "training_load")
    b = _values(previous, "training_load")
    recent_avg = mean(a) if a else None
    historical_avg = mean(b) if b else None
    ratio = None
    if len(a) == 7 and len(b) >= 21 and historical_avg and historical_avg > 0:
        ratio = round(recent_avg / historical_avg, 2)
    return {"recent_days": len(a), "previous_days": len(b),
            "seven_day_mean": round(recent_avg, 2) if recent_avg is not None else None,
            "prior_28_day_mean": round(historical_avg, 2) if historical_avg is not None else None,
            "recent_vs_prior_ratio": ratio,
            "note": "Training context only; not an injury-risk estimate."}


def performance_trend(days, key):
    """Use latest measured value and a separate earlier measurement 7–35 days back."""
    measured = [(d.day, d.metrics[key]) for d in days if d.metrics[key] is not None]
    if not measured:
        return {"latest": None, "change": None, "change_pct": None}
    last_day, latest = measured[-1]
    refs = [(d, v) for d, v in measured if 7 <= (last_day - d).days <= 35]
    output = {"latest": latest, "latest_date": last_day.isoformat(),
              "reference": None, "change": None, "change_pct": None}
    if refs:
        ref_day, reference = refs[0]
        output.update(reference=reference, reference_date=ref_day.isoformat(),
                      change=round(latest - reference, 2),
                      change_pct=round((latest - reference) / reference * 100, 2))
    return output


def recommendation(readiness_result, load):
    score = readiness_result["score"]
    ratio = load["recent_vs_prior_ratio"]
    if score is None:
        return {"label": "Collect baseline", "action": "Log consistent recovery metrics before interpreting readiness.",
                "reason": "At least seven measured baseline days per recovery metric and current values are required."}
    if score < 65:
        return {"label": "Recovery emphasis", "action": "Consider a lighter session or rest and reassess tomorrow.",
                "reason": "Recovery metrics are below the personal baseline today."}
    if ratio is not None and ratio > 1.35:
        return {"label": "Consolidate", "action": "Avoid adding unplanned intensity; keep today's workload controlled.",
                "reason": "Recent average training load exceeds the previous four-week average by more than 35%."}
    return {"label": "Follow planned training", "action": "Use the planned workout, then record recovery and perceived effort.",
            "reason": "The available recovery signals do not trigger the conservative workload checks."}


def analyze(days):
    if not days:
        raise ValueError("No daily records")
    days = sorted(days, key=lambda d: d.day)
    recover = readiness(days)
    load = load_context(days)
    from .periods import calendar_views
    return {
        "calendar_views": calendar_views(days),
        "as_of": days[-1].day.isoformat(),
        "record_count": len(days),
        "readiness": recover,
        "training_load": load,
        "performance": {key: performance_trend(days, key) for key in ("vo2max", "ftp_w")},
        "recommendation": recommendation(recover, load),
        "series": [{"date": d.day.isoformat(), **d.metrics} for d in days],
        "disclaimer": "Exploratory training analytics; not medical advice or validated injury prediction. Missing data remains missing.",
    }
