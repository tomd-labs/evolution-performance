"""Calendar-aware aggregation with explicit measurement completeness.

Each period intersects the report's first through last observed calendar date.
Missing days/measurements are never interpolated or counted as zero.
"""
from datetime import date, timedelta
from calendar import monthrange
from statistics import mean
from .analytics import METRICS

PERIODS = ("week", "month", "year")


def _bounds(day: date, frequency: str) -> tuple[date, date]:
    if frequency == "week":
        start = day - timedelta(days=day.weekday())
        return start, start + timedelta(days=6)
    if frequency == "month":
        return day.replace(day=1), day.replace(day=monthrange(day.year, day.month)[1])
    if frequency == "year":
        return day.replace(month=1, day=1), day.replace(month=12, day=31)
    raise ValueError(f"Unknown calendar period {frequency!r}")


def _label(start, frequency):
    if frequency == "week":
        iso_year, iso_week, _ = start.isocalendar()
        return f"{iso_year}-W{iso_week:02d}"
    if frequency == "month":
        return start.strftime("%Y-%m")
    return str(start.year)


def _coverage(observed, expected):
    return round(observed / expected * 100, 1) if expected else None


def aggregate_periods(days, frequency):
    """Return chronologically ordered calendar-period summaries.

    Expected days count only dates within the observed report extent. Edge
    periods retain their full-calendar boundaries and are flagged as partial.
    All absent periods inside the extent are returned with zero coverage.
    Counts, coverage and observations are shown separately from values.
    """
    if frequency not in PERIODS:
        raise ValueError(f"Unknown calendar period {frequency!r}")
    if not days:
        return []
    days = sorted(days, key=lambda item: item.day)
    by_date = {d.day: d for d in days}
    if len(by_date) != len(days):
        raise ValueError("Duplicate input dates")
    first, last = days[0].day, days[-1].day
    cursor, end = _bounds(first, frequency)
    result = []
    while cursor <= last:
        effective_start, effective_end = max(first, cursor), min(last, end)
        expected = (effective_end - effective_start).days + 1
        calendar_days = (end - cursor).days + 1
        records = [by_date[d] for i in range(expected)
                   if (d := effective_start + timedelta(days=i)) in by_date]
        metrics = {}
        for metric in METRICS:
            measured = [(d.day, d.metrics[metric]) for d in records if d.metrics[metric] is not None]
            values = [value for _, value in measured]
            info = {
                "observations": len(values),
                "coverage_pct": _coverage(len(values), expected),
                "mean_observed": round(mean(values), 2) if values else None,
                "min_observed": min(values) if values else None,
                "max_observed": max(values) if values else None,
                "latest_observed": values[-1] if values else None,
                "latest_date": measured[-1][0].isoformat() if measured else None,
            }
            if metric == "training_load":
                # Observed load is a partial total unless coverage is 100%.
                info["sum_observed"] = round(sum(values), 2) if values else None
            metrics[metric] = info
        result.append({
            "period": _label(cursor, frequency),
            "calendar_start": cursor.isoformat(),
            "calendar_end": end.isoformat(),
            "observed_extent_start": effective_start.isoformat(),
            "observed_extent_end": effective_end.isoformat(),
            "calendar_days": calendar_days,
            "expected_days": expected,
            "record_days": len(records),
            "record_coverage_pct": _coverage(len(records), expected),
            "boundary_partial": expected < calendar_days,
            "metrics": metrics,
        })
        if end >= last:
            break
        cursor, end = _bounds(end + timedelta(days=1), frequency)
    return result


def calendar_views(days):
    """Weekly, monthly and yearly aggregations over an identical source extent."""
    return {frequency: aggregate_periods(days, frequency) for frequency in PERIODS}
